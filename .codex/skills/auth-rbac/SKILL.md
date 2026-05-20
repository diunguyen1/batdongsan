---
name: auth-rbac
description: >
  Role-Based Access Control (RBAC) system with Google OAuth login, SQL-backed user
  roles, and session management. Use when building or extending: user authentication,
  Google login, role management, permission checks, protected routes, admin panels,
  user management APIs, or any feature involving: login, logout, session, JWT, role,
  permission, access control, ADMIN, USER, withAuth, withPermission, NextAuth,
  OAuth, Google Auth, authorize, forbidden, unauthorized. Also trigger when asked
  to "add a new role", "protect this route", "check if user is admin", "create user
  management page", or "set up authentication".
---

# Auth & RBAC System

Hệ thống xác thực và phân quyền: **Google OAuth** làm Identity Provider,
**SQL database** làm source of truth cho roles, **JWT session** làm transport.

> **Stack mặc định:** Next.js App Router + NextAuth v5 + Drizzle ORM + PostgreSQL
> Xem `references/adapters.md` để adapt sang Express, Fastify, hoặc DB khác.

## Khi nào dùng

- Setup auth cho project mới
- Thêm role mới vào hệ thống
- Protect API route hoặc page
- Xây dựng user management UI
- Debug auth issues (401/403, session không đúng)

## Khi KHÔNG dùng

- Auth bằng email/password thuần túy (xem references/adapters.md)
- Auth không cần phân quyền đơn giản

---

## Kiến trúc tổng quan

```
Browser → Edge Middleware → Next.js Routes
              ↓                    ↓
         JWT Check           withAuth()
         (no DB call)             ↓
              ↓             withPermission()
         Redirect/Allow           ↓
                            DB Query (roles)
                                  ↓
                            PostgreSQL
```

**3 tầng bảo vệ, theo thứ tự:**

| Tầng | File | Nhiệm vụ | DB call? |
|------|------|---------|---------|
| 1. Edge Middleware | `middleware.ts` | Block unauthenticated requests | ❌ Không |
| 2. Server Layout | `(protected)/layout.tsx` | Double-check session cho pages | ❌ Không |
| 3. API Wrappers | `withAuth` + `withPermission` | Auth + Role check cho APIs | ✅ Có thể |

---

## Database Schema

```sql
-- Bước 1: Tạo enums
CREATE TYPE app_role AS ENUM ('ADMIN', 'USER');
CREATE TYPE scope_type AS ENUM ('SYSTEM', 'CUSTOM');

-- Bước 2: Bảng users
CREATE TABLE users (
  id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email      TEXT UNIQUE NOT NULL,
  name       TEXT,
  image      TEXT,                          -- Avatar URL từ Google
  is_active  BOOLEAN DEFAULT true NOT NULL, -- Soft disable
  last_login TIMESTAMP,
  created_at TIMESTAMP DEFAULT now() NOT NULL,
  updated_at TIMESTAMP DEFAULT now() NOT NULL
);

-- Bước 3: Bảng user_roles (N roles per user)
CREATE TABLE user_roles (
  id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id    UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role       app_role NOT NULL,
  scope_type scope_type DEFAULT 'SYSTEM' NOT NULL,
  scope_id   UUID,                          -- NULL = system-wide role
  created_at TIMESTAMP DEFAULT now() NOT NULL,
  UNIQUE(user_id, role, scope_id)           -- Không duplicate role
);

CREATE INDEX user_roles_user_id_idx ON user_roles(user_id);
```

**Drizzle ORM schema** — xem `references/drizzle-schema.md`

---

## Flow đăng nhập (Google OAuth)

```
1. User click "Đăng nhập với Google"
   ↓
2. NextAuth redirect → Google OAuth Consent Screen
   ↓
3. Google callback → /api/auth/callback/google
   ↓
4. signIn() callback:
   a. Lấy email từ Google profile
   b. Query DB: users WHERE email = ?
   c. Nếu là ADMIN_EMAIL và chưa có trong DB → auto-create + gán ADMIN role
   d. Nếu không có trong DB → từ chối (redirect /login?error=not_found)
   e. Nếu isActive = false → từ chối (redirect /login?error=disabled)
   f. Update lastLogin
   g. Đính kèm {id, userRoles, primaryRole} vào user object
   ↓
5. jwt() callback: lưu userId, userRoles, primaryRole vào JWT token
   ↓
6. session() callback: map token → session.user
   ↓
7. Redirect /dashboard (hoặc callbackUrl)
```

**Lưu ý quan trọng:**
- Google chỉ xác thực danh tính (email đúng, không bị hack)
- DB mới là nơi quyết định ai được vào (email phải có trong `users` table)
- JWT lưu roles để không cần query DB mỗi request

---

## Cài đặt

### 1. Environment Variables

```bash
# .env.local
DATABASE_URL=postgresql://user:pass@host/dbname?sslmode=require

# NextAuth v5
AUTH_SECRET=<openssl rand -base64 32>
NEXTAUTH_URL=http://localhost:3000

# Google OAuth — tạo tại console.cloud.google.com/apis/credentials
# Authorized redirect URIs: {NEXTAUTH_URL}/api/auth/callback/google
GOOGLE_CLIENT_ID=xxx.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=xxx

# Admin bootstrap — email này tự động được ADMIN khi login lần đầu
ADMIN_EMAIL=your-admin@gmail.com
```

### 2. Google Cloud Console Setup

```
1. Vào: console.cloud.google.com
2. APIs & Services → Credentials → Create OAuth 2.0 Client ID
3. Application type: Web application
4. Authorized redirect URIs: https://yourdomain.com/api/auth/callback/google
5. Copy Client ID và Client Secret → .env
```

### 3. Dependencies

```bash
npm install next-auth@beta drizzle-orm @neondatabase/serverless
npm install -D drizzle-kit
```

---

## Core Files — Copy & Adapt

### lib/auth/types.ts

```typescript
import type { Session } from 'next-auth'

// Mở rộng: thêm roles vào đây
export type AppRole = 'ADMIN' | 'USER'
// export type AppRole = 'ADMIN' | 'MANAGER' | 'EDITOR' | 'USER'

export interface UserRoleEntry {
  role: AppRole
  scopeType: 'SYSTEM' | 'CUSTOM'
  scopeId?: string | null
}

export interface AppUser {
  id: string
  email: string
  name?: string | null
  image?: string | null
  primaryRole: AppRole          // Role cao nhất
  userRoles: UserRoleEntry[]    // Tất cả roles
}

export type AppSession = Session & { user: AppUser }

// Type guards — dùng trong UI và API
export const isAdmin = (s: AppSession | null) =>
  s?.user?.primaryRole === 'ADMIN'

export const hasRole = (s: AppSession | null, role: AppRole) =>
  s?.user?.userRoles?.some(r => r.role === role) ?? false
```

---

### lib/auth/withAuth.ts

```typescript
import { auth } from '@/app/api/auth/[...nextauth]/route'
import { NextResponse } from 'next/server'
import type { AppSession } from '@/lib/auth/types'

type AuthHandler = (
  req: Request,
  ctx: { session: AppSession; params?: Record<string, string> }
) => Promise<Response>

/**
 * Wrap API handler — yêu cầu đăng nhập.
 * @example
 * export const GET = withAuth(async (req, { session }) => {
 *   return NextResponse.json({ userId: session.user.id })
 * })
 */
export function withAuth(handler: AuthHandler) {
  return async (req: Request, context?: { params?: Record<string, string> }) => {
    const session = await auth() as AppSession
    if (!session?.user) {
      return NextResponse.json(
        { success: false, error: 'Chưa đăng nhập', code: 'UNAUTHORIZED' },
        { status: 401 }
      )
    }
    return handler(req, { session, params: context?.params })
  }
}
```

---

### lib/auth/withPermission.ts

```typescript
import { NextResponse } from 'next/server'
import type { AppRole, AppSession } from '@/lib/auth/types'

type PermissionHandler = (
  req: Request,
  ctx: { session: AppSession; params?: Record<string, string> }
) => Promise<Response>

// ADMIN luôn có full access — không cần thêm vào requiredRoles
export function hasRequiredRole(session: AppSession, roles: AppRole[]): boolean {
  const userRoleList = session.user?.userRoles?.map(r => r.role) ?? []
  if (userRoleList.includes('ADMIN')) return true
  return roles.some(r => userRoleList.includes(r))
}

/**
 * Wrap handler — kiểm tra role. Dùng sau withAuth.
 * @example
 * export const DELETE = withAuth(
 *   withPermission(['ADMIN'])(async (req, { session }) => { ... })
 * )
 */
export function withPermission(requiredRoles: AppRole[]) {
  return (handler: PermissionHandler) =>
    (req: Request, ctx: { session: AppSession; params?: Record<string, string> }) => {
      if (!hasRequiredRole(ctx.session, requiredRoles)) {
        return Promise.resolve(
          NextResponse.json(
            { success: false, error: 'Không có quyền', code: 'FORBIDDEN' },
            { status: 403 }
          )
        )
      }
      return handler(req, ctx)
    }
}
```

---

### middleware.ts

```typescript
import { auth } from '@/app/api/auth/[...nextauth]/route'
import { NextResponse } from 'next/server'

// Routes public — không cần auth
const PUBLIC_ROUTES = ['/login', '/api/auth', '/about', '/pricing']

export default auth((req) => {
  const { nextUrl, auth: session } = req
  const isPublic = PUBLIC_ROUTES.some(r => nextUrl.pathname.startsWith(r))

  if (isPublic) return NextResponse.next()

  if (!session?.user) {
    const loginUrl = new URL('/login', nextUrl.origin)
    loginUrl.searchParams.set('callbackUrl', nextUrl.pathname)
    return NextResponse.redirect(loginUrl)
  }

  return NextResponse.next()
})

export const config = {
  matcher: ['/((?!_next/static|_next/image|favicon.ico|icons/|manifest.json).*)'],
}
```

---

## Patterns sử dụng

### Pattern 1 — API chỉ cần login

```typescript
// app/api/posts/route.ts
export const GET = withAuth(async (req, { session }) => {
  const posts = await db.query.posts.findMany({
    where: eq(posts.userId, session.user.id)
  })
  return NextResponse.json({ success: true, data: posts })
})
```

### Pattern 2 — API cần role cụ thể

```typescript
// ADMIN only
export const DELETE = withAuth(
  withPermission(['ADMIN'])(async (req, { session }) => {
    // Chỉ ADMIN đến được đây
    return NextResponse.json({ success: true })
  })
)

// Nhiều roles
export const PATCH = withAuth(
  withPermission(['ADMIN', 'MANAGER'])(async (req, { session }) => {
    return NextResponse.json({ success: true })
  })
)
```

### Pattern 3 — Server Page/Component

```typescript
// app/(protected)/dashboard/page.tsx
import { auth } from '@/app/api/auth/[...nextauth]/route'
import { redirect } from 'next/navigation'
import type { AppSession } from '@/lib/auth/types'

export default async function DashboardPage() {
  const session = await auth() as AppSession
  if (!session?.user) redirect('/login')

  return <div>Chào {session.user.name} ({session.user.primaryRole})</div>
}
```

### Pattern 4 — Client Component

```typescript
'use client'
import { useSession } from 'next-auth/react'

export default function UserMenu() {
  const { data: session, status } = useSession()
  if (status === 'loading') return <Spinner />
  if (!session) return null

  return (
    <div>
      <img src={session.user?.image ?? ''} alt="avatar" />
      <span>{session.user?.name}</span>
    </div>
  )
}
```

### Pattern 5 — Conditional UI theo role

```typescript
import { isAdmin } from '@/lib/auth/types'

function AdminPanel({ session }: { session: AppSession }) {
  if (!isAdmin(session)) return null
  return <AdminDashboard />
}

function ActionButton({ session }: { session: AppSession }) {
  const canEdit = hasRole(session, 'ADMIN') || hasRole(session, 'EDITOR')
  return <button disabled={!canEdit}>Edit</button>
}
```

---

## Response Format chuẩn

```typescript
// ✅ Thành công
{ success: true, data: any }
{ success: true, data: any, meta: { total, page } }  // Có pagination

// ❌ Lỗi — error codes chuẩn
{ success: false, error: 'Chưa đăng nhập', code: 'UNAUTHORIZED' }   // 401
{ success: false, error: 'Không có quyền',  code: 'FORBIDDEN' }      // 403
{ success: false, error: 'Không tìm thấy',  code: 'NOT_FOUND' }      // 404
{ success: false, error: 'Dữ liệu sai',     code: 'BAD_REQUEST' }    // 400
{ success: false, error: 'Lỗi server',       code: 'INTERNAL_ERROR' } // 500
```

---

## Anti-patterns — TUYỆT ĐỐI KHÔNG

```typescript
// ❌ Trust role từ request header (bị fake dễ dàng)
const role = req.headers.get('x-user-role')

// ✅ Lấy từ session (đã verify bởi NextAuth)
const role = session.user.primaryRole

// ❌ API không protected
export async function GET(req: Request) {
  return NextResponse.json(await db.query.users.findMany())
}

// ✅ Luôn wrap withAuth (ít nhất)
export const GET = withAuth(async (req, { session }) => {
  return NextResponse.json({ success: true, data: await db.query.users.findMany() })
})

// ❌ Gọi DB trong middleware (edge runtime limit + slow)
export default auth(async (req) => {
  const user = await db.query.users.findFirst(...)  // ❌
})

// ✅ Middleware chỉ check JWT token
export default auth((req) => {
  if (!req.auth?.user) return redirect('/login')  // ✅
})

// ❌ Lưu role trong localStorage (XSS risk, client-side trust)
localStorage.setItem('role', 'ADMIN')

// ✅ Role luôn từ server session
const { data: session } = useSession()
const role = session?.user?.primaryRole
```

---

## Thêm role mới

**3 bước:**

```typescript
// Bước 1: lib/db/schema/users.ts — thêm vào enum
export const appRoleEnum = pgEnum('app_role', ['ADMIN', 'MANAGER', 'EDITOR', 'USER'])

// Bước 2: lib/auth/types.ts — cập nhật type
export type AppRole = 'ADMIN' | 'MANAGER' | 'EDITOR' | 'USER'

// Bước 3: chạy migration
// npm run db:generate && npm run db:migrate

// Dùng ngay:
export const POST = withAuth(
  withPermission(['ADMIN', 'MANAGER'])(async (req, { session }) => { ... })
)
```

---

## Xem thêm

Chi tiết trong `references/`:
- `drizzle-schema.md` — Full Drizzle schema + migrations
- `nextauth-config.md` — NextAuth v5 config đầy đủ với callbacks
- `user-management-api.md` — CRUD API cho admin quản lý users
- `adapters.md` — Adapt sang Express, Fastify, Prisma, MySQL
