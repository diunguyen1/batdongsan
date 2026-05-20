# Drizzle ORM Schema & User Management API

## lib/db/schema/users.ts — Full Schema

```typescript
import {
  pgTable, pgEnum, uuid, text, boolean, timestamp, unique, index
} from 'drizzle-orm/pg-core'
import { relations } from 'drizzle-orm'

// ── Enums — thêm roles tại đây ────────────────────────────────────
export const appRoleEnum  = pgEnum('app_role',   ['ADMIN', 'USER'])
export const scopeTypeEnum = pgEnum('scope_type', ['SYSTEM', 'CUSTOM'])

// ── Users ──────────────────────────────────────────────────────────
export const users = pgTable('users', {
  id:        uuid('id').primaryKey().defaultRandom(),
  email:     text('email').notNull().unique(),
  name:      text('name'),
  image:     text('image'),
  isActive:  boolean('is_active').default(true).notNull(),
  lastLogin: timestamp('last_login'),
  createdAt: timestamp('created_at').defaultNow().notNull(),
  updatedAt: timestamp('updated_at').defaultNow().notNull(),
})

// ── User Roles (N roles per user) ─────────────────────────────────
export const userRoles = pgTable('user_roles', {
  id:        uuid('id').primaryKey().defaultRandom(),
  userId:    uuid('user_id').notNull().references(() => users.id, { onDelete: 'cascade' }),
  role:      appRoleEnum('role').notNull(),
  scopeType: scopeTypeEnum('scope_type').notNull().default('SYSTEM'),
  scopeId:   uuid('scope_id'),  // NULL = system-wide; UUID = scoped to resource
  createdAt: timestamp('created_at').defaultNow().notNull(),
}, (t) => [
  unique().on(t.userId, t.role, t.scopeId),
  index('user_roles_user_id_idx').on(t.userId),
])

// ── Relations ──────────────────────────────────────────────────────
export const usersRelations = relations(users, ({ many }) => ({
  userRoles: many(userRoles),
}))
export const userRolesRelations = relations(userRoles, ({ one }) => ({
  user: one(users, { fields: [userRoles.userId], references: [users.id] }),
}))

// ── Inferred Types ─────────────────────────────────────────────────
export type User    = typeof users.$inferSelect
export type NewUser = typeof users.$inferInsert
export type UserRole    = typeof userRoles.$inferSelect
export type NewUserRole = typeof userRoles.$inferInsert
export type AppRole = 'ADMIN' | 'USER'
```

## lib/db/index.ts — Singleton

```typescript
import { neon } from '@neondatabase/serverless'
import { drizzle } from 'drizzle-orm/neon-http'
import * as usersSchema from './schema/users'

const schema = {
  ...usersSchema,
  // ...otherSchema,  ← thêm schema mới tại đây
}

function createDb() {
  const url = process.env.DATABASE_URL
  if (!url) throw new Error('DATABASE_URL is not set')
  return drizzle(neon(url), { schema })
}

// Singleton — tránh multiple connections trong Next.js dev hot reload
const globalForDb = globalThis as unknown as { db: ReturnType<typeof createDb> | undefined }
export const db = globalForDb.db ?? createDb()
if (process.env.NODE_ENV !== 'production') globalForDb.db = db

export type DB = typeof db
export * from './schema/users'
```

## drizzle.config.ts

```typescript
import { defineConfig } from 'drizzle-kit'

export default defineConfig({
  schema:    './lib/db/schema/*.ts',
  out:       './drizzle/migrations',
  dialect:   'postgresql',
  dbCredentials: {
    url: process.env.DATABASE_URL!,
  },
  verbose: true,
  strict:  true,
})
```

## package.json scripts

```json
{
  "scripts": {
    "db:generate": "drizzle-kit generate",
    "db:migrate":  "drizzle-kit migrate",
    "db:studio":   "drizzle-kit studio",
    "db:push":     "drizzle-kit push"
  }
}
```

---

## User Management API — app/api/admin/users/route.ts

```typescript
import { NextResponse } from 'next/server'
import { withAuth } from '@/lib/auth/withAuth'
import { withPermission } from '@/lib/auth/withPermission'
import { db, users, userRoles } from '@/lib/db'
import { eq, desc, and, isNull } from 'drizzle-orm'
import { z } from 'zod'

// GET /api/admin/users — Danh sách users
export const GET = withAuth(
  withPermission(['ADMIN'])(async (req) => {
    const allUsers = await db.query.users.findMany({
      with: { userRoles: true },
      orderBy: (u, { desc }) => [desc(u.createdAt)],
    })

    return NextResponse.json({
      success: true,
      data: allUsers.map(u => ({
        id:        u.id,
        email:     u.email,
        name:      u.name,
        image:     u.image,
        isActive:  u.isActive,
        lastLogin: u.lastLogin,
        roles:     u.userRoles.map(r => r.role),
        createdAt: u.createdAt,
      })),
    })
  })
)

// POST /api/admin/users — Tạo user mới (hoặc add user vào whitelist)
const CreateUserSchema = z.object({
  email: z.string().email(),
  name:  z.string().optional(),
  role:  z.enum(['ADMIN', 'USER']).default('USER'),
})

export const POST = withAuth(
  withPermission(['ADMIN'])(async (req) => {
    const body = CreateUserSchema.safeParse(await req.json())
    if (!body.success) {
      return NextResponse.json(
        { success: false, error: body.error.message, code: 'BAD_REQUEST' },
        { status: 400 }
      )
    }

    const { email, name, role } = body.data

    const result = await db.transaction(async (tx) => {
      const [user] = await tx.insert(users).values({
        email: email.toLowerCase(),
        name: name ?? email,
        isActive: true,
      }).returning()

      await tx.insert(userRoles).values({
        userId: user.id, role, scopeType: 'SYSTEM', scopeId: null,
      })
      return user
    })

    return NextResponse.json({ success: true, data: result }, { status: 201 })
  })
)

// PATCH /api/admin/users — Gán/đổi role
const UpdateRoleSchema = z.object({
  userId: z.string().uuid(),
  role:   z.enum(['ADMIN', 'USER']),
})

export const PATCH = withAuth(
  withPermission(['ADMIN'])(async (req) => {
    const body = UpdateRoleSchema.safeParse(await req.json())
    if (!body.success) {
      return NextResponse.json(
        { success: false, error: body.error.message, code: 'BAD_REQUEST' },
        { status: 400 }
      )
    }

    const { userId, role } = body.data

    // Upsert: thêm nếu chưa có, bỏ qua nếu đã có
    await db.insert(userRoles).values({
      userId, role, scopeType: 'SYSTEM', scopeId: null,
    }).onConflictDoNothing()

    return NextResponse.json({ success: true, message: 'Gán role thành công' })
  })
)

// DELETE /api/admin/users — Vô hiệu hóa user (soft delete)
export const DELETE = withAuth(
  withPermission(['ADMIN'])(async (req) => {
    const { searchParams } = new URL(req.url)
    const userId = searchParams.get('userId')
    if (!userId) {
      return NextResponse.json(
        { success: false, error: 'Thiếu userId', code: 'BAD_REQUEST' },
        { status: 400 }
      )
    }

    await db.update(users).set({ isActive: false }).where(eq(users.id, userId))
    return NextResponse.json({ success: true, message: 'Đã vô hiệu hóa user' })
  })
)
```

---

## Admin UI — User Management Dashboard

```tsx
// app/(protected)/admin/users/page.tsx
import { auth } from '@/app/api/auth/[...nextauth]/route'
import { redirect } from 'next/navigation'
import type { AppSession } from '@/lib/auth/types'
import { db } from '@/lib/db'

export default async function UsersPage() {
  const session = await auth() as AppSession
  if (session?.user?.primaryRole !== 'ADMIN') redirect('/dashboard')

  const users = await db.query.users.findMany({
    with: { userRoles: true },
    orderBy: (u, { desc }) => [desc(u.createdAt)],
  })

  return (
    <div className="container mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">Quản lý người dùng</h1>
      <table className="w-full border-collapse">
        <thead>
          <tr className="bg-gray-50">
            <th className="text-left p-3 border">Email</th>
            <th className="text-left p-3 border">Tên</th>
            <th className="text-left p-3 border">Roles</th>
            <th className="text-left p-3 border">Trạng thái</th>
            <th className="text-left p-3 border">Đăng nhập cuối</th>
          </tr>
        </thead>
        <tbody>
          {users.map(user => (
            <tr key={user.id} className="hover:bg-gray-50">
              <td className="p-3 border">{user.email}</td>
              <td className="p-3 border">{user.name ?? '—'}</td>
              <td className="p-3 border">
                {user.userRoles.map(r => (
                  <span key={r.id}
                    className="inline-block px-2 py-0.5 mr-1 text-xs
                               bg-blue-100 text-blue-800 rounded-full">
                    {r.role}
                  </span>
                ))}
              </td>
              <td className="p-3 border">
                <span className={`text-xs px-2 py-0.5 rounded-full ${
                  user.isActive
                    ? 'bg-green-100 text-green-800'
                    : 'bg-red-100 text-red-800'
                }`}>
                  {user.isActive ? 'Active' : 'Disabled'}
                </span>
              </td>
              <td className="p-3 border text-sm text-gray-500">
                {user.lastLogin
                  ? new Date(user.lastLogin).toLocaleString('vi-VN')
                  : 'Chưa đăng nhập'}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
```

---

## SQL Queries thường dùng (raw SQL / debug)

```sql
-- Xem tất cả users và roles
SELECT u.email, u.name, u.is_active, r.role, r.scope_type
FROM users u
LEFT JOIN user_roles r ON r.user_id = u.id
ORDER BY u.created_at DESC;

-- Thêm user thủ công
INSERT INTO users (email, name, is_active)
VALUES ('newuser@gmail.com', 'Nguyen Van B', true);

-- Gán role
INSERT INTO user_roles (user_id, role, scope_type)
VALUES (
  (SELECT id FROM users WHERE email = 'newuser@gmail.com'),
  'USER',
  'SYSTEM'
) ON CONFLICT DO NOTHING;

-- Vô hiệu hóa user
UPDATE users SET is_active = false WHERE email = 'user@gmail.com';

-- Xóa role
DELETE FROM user_roles
WHERE user_id = (SELECT id FROM users WHERE email = 'user@gmail.com')
AND role = 'ADMIN';
```
