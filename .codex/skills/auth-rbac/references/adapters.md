# Auth RBAC Adapters

## Adapt sang stack khác ngoài Next.js + Drizzle + Neon

---

## Express.js Adapter

```typescript
// middleware/auth.ts
import { Request, Response, NextFunction } from 'express'
import { getServerSession } from 'next-auth'
import { authOptions } from '../config/auth'
import type { AppRole } from '../types/auth'

// Extend Express Request
declare global {
  namespace Express {
    interface Request {
      session?: { user: AppUser }
    }
  }
}

// withAuth middleware
export function requireAuth(req: Request, res: Response, next: NextFunction) {
  const session = req.session  // Hoặc JWT từ Authorization header
  if (!session?.user) {
    return res.status(401).json({ success: false, error: 'Unauthorized', code: 'UNAUTHORIZED' })
  }
  next()
}

// withPermission middleware factory
export function requireRole(...roles: AppRole[]) {
  return (req: Request, res: Response, next: NextFunction) => {
    const userRoles = req.session?.user?.userRoles?.map(r => r.role) ?? []
    if (userRoles.includes('ADMIN') || roles.some(r => userRoles.includes(r))) {
      return next()
    }
    return res.status(403).json({ success: false, error: 'Forbidden', code: 'FORBIDDEN' })
  }
}

// Dùng trong routes:
// router.get('/admin/users', requireAuth, requireRole('ADMIN'), handler)
// router.post('/posts', requireAuth, handler)
```

### JWT-based Auth (Express + stateless)

```typescript
import jwt from 'jsonwebtoken'

export function jwtAuth(req: Request, res: Response, next: NextFunction) {
  const token = req.headers.authorization?.replace('Bearer ', '')
  if (!token) {
    return res.status(401).json({ success: false, code: 'UNAUTHORIZED' })
  }

  try {
    const payload = jwt.verify(token, process.env.JWT_SECRET!) as any
    req.session = {
      user: {
        id: payload.userId,
        email: payload.email,
        primaryRole: payload.primaryRole,
        userRoles: payload.userRoles,
      }
    }
    next()
  } catch {
    return res.status(401).json({ success: false, code: 'TOKEN_INVALID' })
  }
}
```

---

## Fastify Adapter

```typescript
// plugins/auth.ts
import fp from 'fastify-plugin'
import type { FastifyRequest, FastifyReply } from 'fastify'
import type { AppRole } from '../types/auth'

declare module 'fastify' {
  interface FastifyRequest {
    user?: AppUser
  }
}

export const authPlugin = fp(async (fastify) => {
  // Decorator
  fastify.decorate('authenticate', async (req: FastifyRequest, reply: FastifyReply) => {
    const token = req.headers.authorization?.replace('Bearer ', '')
    if (!token) {
      return reply.status(401).send({ success: false, code: 'UNAUTHORIZED' })
    }
    try {
      const payload = fastify.jwt.verify<AppUser>(token)
      req.user = payload
    } catch {
      return reply.status(401).send({ success: false, code: 'TOKEN_INVALID' })
    }
  })

  fastify.decorate('requireRole', (...roles: AppRole[]) =>
    async (req: FastifyRequest, reply: FastifyReply) => {
      const userRoles = req.user?.userRoles?.map(r => r.role) ?? []
      if (!userRoles.includes('ADMIN') && !roles.some(r => userRoles.includes(r))) {
        return reply.status(403).send({ success: false, code: 'FORBIDDEN' })
      }
    }
  )
})

// Dùng trong routes:
// fastify.get('/admin', { preHandler: [fastify.authenticate, fastify.requireRole('ADMIN')] }, handler)
```

---

## Prisma Adapter (thay Drizzle)

```typescript
// lib/db.ts
import { PrismaClient } from '@prisma/client'
const globalForPrisma = globalThis as unknown as { prisma: PrismaClient }
export const prisma = globalForPrisma.prisma ?? new PrismaClient()
if (process.env.NODE_ENV !== 'production') globalForPrisma.prisma = prisma

// prisma/schema.prisma
// enum AppRole { ADMIN USER }
// enum ScopeType { SYSTEM CUSTOM }
//
// model User {
//   id        String     @id @default(uuid())
//   email     String     @unique
//   name      String?
//   image     String?
//   isActive  Boolean    @default(true)
//   lastLogin DateTime?
//   createdAt DateTime   @default(now())
//   updatedAt DateTime   @updatedAt
//   userRoles UserRole[]
// }
//
// model UserRole {
//   id        String    @id @default(uuid())
//   userId    String
//   role      AppRole
//   scopeType ScopeType @default(SYSTEM)
//   scopeId   String?
//   createdAt DateTime  @default(now())
//   user      User      @relation(fields: [userId], references: [id], onDelete: Cascade)
//   @@unique([userId, role, scopeId])
//   @@index([userId])
// }

// Trong NextAuth signIn callback — thay db.query bằng prisma:
async function fetchUserFromDB(email: string) {
  return prisma.user.findUnique({
    where: { email },
    include: { userRoles: true }
  })
}
```

---

## MySQL Adapter (thay PostgreSQL/Neon)

```typescript
// Thay neon driver bằng mysql2
import mysql from 'mysql2/promise'
import { drizzle } from 'drizzle-orm/mysql2'

const pool = mysql.createPool({ uri: process.env.DATABASE_URL })
export const db = drizzle(pool, { schema, mode: 'default' })

// Schema thay đổi:
// - uuid() → varchar('id', { length: 36 }).primaryKey().$defaultFn(() => crypto.randomUUID())
// - pgEnum → mysqlEnum
// - pgTable → mysqlTable
// import { mysqlTable, mysqlEnum, varchar, boolean, datetime } from 'drizzle-orm/mysql-core'
```

---

## Email/Password Provider (thêm vào Google)

```typescript
// Trong NextAuth providers array — thêm sau Google:
import Credentials from 'next-auth/providers/credentials'
import bcrypt from 'bcryptjs'

Credentials({
  credentials: {
    email:    { label: 'Email', type: 'email' },
    password: { label: 'Password', type: 'password' },
  },
  async authorize(credentials) {
    if (!credentials?.email || !credentials?.password) return null

    const user = await db.query.users.findFirst({
      where: eq(users.email, credentials.email.toLowerCase()),
      with: { userRoles: true }
    })

    if (!user || !user.isActive) return null

    // users table cần thêm column: passwordHash TEXT
    const valid = await bcrypt.compare(credentials.password, user.passwordHash ?? '')
    if (!valid) return null

    return {
      id:       user.id,
      email:    user.email,
      name:     user.name,
      _dbData: {
        id:          user.id,
        userRoles:   user.userRoles,
        primaryRole: getPrimaryRole(user.userRoles),
      }
    }
  }
})
```

---

## Multi-tenant / Scoped Roles

Dùng `scopeType: 'CUSTOM'` và `scopeId` để implement scoped roles:

```typescript
// Ví dụ: user là ADMIN của organization A, USER của organization B
const userRoles = [
  { role: 'ADMIN', scopeType: 'CUSTOM', scopeId: 'org-a-uuid' },
  { role: 'USER',  scopeType: 'CUSTOM', scopeId: 'org-b-uuid' },
]

// Check trong API:
export function hasRoleInScope(session: AppSession, role: AppRole, scopeId: string): boolean {
  return session.user.userRoles.some(r =>
    r.role === role && (r.scopeType === 'SYSTEM' || r.scopeId === scopeId)
  )
}

// Dùng:
// hasRoleInScope(session, 'ADMIN', req.params.orgId)
```

---

## Checklist trước khi deploy

```
Auth & Security:
[ ] AUTH_SECRET đủ dài (>= 32 chars, random)
[ ] GOOGLE_CLIENT_ID và SECRET đúng cho production domain
[ ] Authorized redirect URIs trong Google Console có production URL
[ ] DATABASE_URL dùng sslmode=require (PostgreSQL)
[ ] ADMIN_EMAIL đã set đúng

Middleware:
[ ] PUBLIC_ROUTES bao gồm /api/auth (tránh redirect loop)
[ ] matcher pattern đúng (bỏ qua _next/static, favicon, icons)

Database:
[ ] Migrations đã chạy: npm run db:migrate
[ ] users table có ít nhất 1 ADMIN user
[ ] Indexes đã tạo (user_roles_user_id_idx)

Session:
[ ] Session maxAge phù hợp (không quá dài cho sensitive apps)
[ ] Logout invalidate server-side session nếu cần (đặc biệt với database sessions)
```
