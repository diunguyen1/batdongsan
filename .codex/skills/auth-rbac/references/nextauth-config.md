# NextAuth v5 — Full Config Reference

## app/api/auth/[...nextauth]/route.ts

File này là trái tim của auth system. Copy và điều chỉnh theo project.

```typescript
import NextAuth from 'next-auth'
import Google from 'next-auth/providers/google'
import { db, users, userRoles } from '@/lib/db'
import { eq } from 'drizzle-orm'
import type { AppRole } from '@/lib/auth/types'
import type { Session } from 'next-auth'

const ADMIN_EMAIL = process.env.ADMIN_EMAIL?.toLowerCase() ?? ''

// Thứ tự ưu tiên — role đầu tiên = primaryRole
const ROLE_PRIORITY: AppRole[] = ['ADMIN', 'USER']
// Mở rộng: ['ADMIN', 'MANAGER', 'EDITOR', 'USER']

function getPrimaryRole(roles: { role: AppRole }[]): AppRole {
  if (roles.length === 0) return 'USER'
  const sorted = [...roles].sort(
    (a, b) => ROLE_PRIORITY.indexOf(a.role) - ROLE_PRIORITY.indexOf(b.role)
  )
  return sorted[0].role
}

async function fetchUserFromDB(email: string) {
  return db.query.users.findFirst({
    where: eq(users.email, email),
    with: {
      userRoles: { columns: { role: true, scopeType: true, scopeId: true } },
    },
  })
}

async function refreshTokenFromDB(token: any, email: string) {
  try {
    const dbUser = await fetchUserFromDB(email)
    if (dbUser) {
      const roleList = dbUser.userRoles as { role: AppRole; scopeType: string; scopeId: string | null }[]
      token.userId = dbUser.id
      token.userRoles = roleList
      token.primaryRole = getPrimaryRole(roleList)
    }
  } catch (err) {
    console.error('[jwt] refreshTokenFromDB error:', err)
  }
}

export const { handlers, auth, signIn, signOut } = NextAuth({
  providers: [
    Google({
      clientId: process.env.GOOGLE_CLIENT_ID!,
      clientSecret: process.env.GOOGLE_CLIENT_SECRET!,
    }),
    // Thêm providers khác tại đây:
    // GitHub({ clientId: ..., clientSecret: ... }),
    // Microsoft Entra ID, etc.
  ],

  callbacks: {
    // ── signIn: chạy ngay sau khi Google xác thực thành công
    async signIn({ user }) {
      const email = user.email?.toLowerCase()
      if (!email) return false

      try {
        const dbUser = await fetchUserFromDB(email)
        const isAdminEmail = email === ADMIN_EMAIL

        // Bootstrap: auto-create ADMIN nếu là admin email và DB còn trống
        if (isAdminEmail && !dbUser) {
          const result = await db.transaction(async (tx) => {
            const [newUser] = await tx.insert(users).values({
              email,
              name: user.name ?? email,
              image: user.image ?? null,
              isActive: true,
              lastLogin: new Date(),
            }).returning()

            await tx.insert(userRoles).values({
              userId: newUser.id,
              role: 'ADMIN',
              scopeType: 'SYSTEM',
              scopeId: null,
            })
            return newUser
          })

          ;(user as any)._dbData = {
            id: result.id,
            userRoles: [{ role: 'ADMIN', scopeType: 'SYSTEM', scopeId: null }],
            primaryRole: 'ADMIN',
          }
          return true
        }

        // ── Kiểm soát truy cập ──────────────────────────────────────
        // Option A (default): Chỉ user có trong DB mới được vào
        if (!dbUser) {
          console.warn(`[signIn] Email không trong DB: ${email}`)
          return '/login?error=not_found'
        }

        // Option B: Auto-register mọi Google user (bỏ comment để bật)
        // if (!dbUser) {
        //   const [newUser] = await db.insert(users).values({
        //     email, name: user.name ?? email, image: user.image ?? null,
        //     isActive: true, lastLogin: new Date(),
        //   }).returning()
        //   await db.insert(userRoles).values({
        //     userId: newUser.id, role: 'USER', scopeType: 'SYSTEM'
        //   })
        //   dbUser = await fetchUserFromDB(email)
        // }
        // ─────────────────────────────────────────────────────────────

        if (!dbUser.isActive) {
          console.warn(`[signIn] Account bị vô hiệu hóa: ${email}`)
          return '/login?error=disabled'
        }

        // Update lastLogin
        await db.update(users)
          .set({ lastLogin: new Date() })
          .where(eq(users.email, email))

        // Cache DB data vào user object cho jwt callback
        const roleList = dbUser.userRoles as { role: AppRole; scopeType: string; scopeId: string | null }[]
        ;(user as any)._dbData = {
          id: dbUser.id,
          userRoles: roleList,
          primaryRole: getPrimaryRole(roleList),
        }

        return true
      } catch (error) {
        console.error('[signIn] Lỗi:', error)
        return false
      }
    },

    // ── jwt: chạy khi tạo/refresh JWT token
    async jwt({ token, user }) {
      // Lần đầu sign in
      if (user) {
        const email = user.email?.toLowerCase()
        if (!email) return token
        token.email = email

        const cached = (user as any)._dbData
        if (cached) {
          token.userId    = cached.id
          token.userRoles = cached.userRoles
          token.primaryRole = cached.primaryRole
        } else {
          await refreshTokenFromDB(token, email)
        }
        return token
      }

      // Refresh: lấy lại từ DB nếu cần
      if (!token.userRoles && token.email) {
        await refreshTokenFromDB(token, token.email as string)
      }

      return token
    },

    // ── session: map JWT token → session object
    async session({ session, token }) {
      if (session.user) {
        ;(session as any).user.id          = token.userId as string ?? ''
        ;(session as any).user.userRoles   = token.userRoles ?? []
        ;(session as any).user.primaryRole = token.primaryRole as AppRole ?? 'USER'
      }
      return session as Session
    },
  },

  pages: {
    signIn: '/login',   // Custom login page
    error:  '/login',   // Error redirect về login
  },

  // session strategy: 'jwt' (default, stateless) hoặc 'database'
  // session: { strategy: 'jwt', maxAge: 30 * 24 * 60 * 60 }  // 30 ngày
})

export const { GET, POST } = handlers
```

---

## Login Page — app/login/page.tsx

```tsx
'use client'
import { signIn } from 'next-auth/react'
import { useSearchParams } from 'next/navigation'
import { Suspense } from 'react'

const ERROR_MESSAGES: Record<string, string> = {
  not_found: 'Email của bạn chưa được cấp quyền truy cập. Vui lòng liên hệ admin.',
  disabled:  'Tài khoản của bạn đã bị vô hiệu hóa.',
  default:   'Đã xảy ra lỗi. Vui lòng thử lại.',
}

function LoginContent() {
  const searchParams = useSearchParams()
  const error = searchParams.get('error')
  const callbackUrl = searchParams.get('callbackUrl') ?? '/dashboard'

  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="max-w-md w-full p-8 bg-white rounded-2xl shadow-lg">
        <h1 className="text-2xl font-bold text-center mb-2">Đăng nhập</h1>
        <p className="text-gray-500 text-center mb-8">Dùng tài khoản Google để tiếp tục</p>

        {error && (
          <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
            {ERROR_MESSAGES[error] ?? ERROR_MESSAGES.default}
          </div>
        )}

        <button
          onClick={() => signIn('google', { callbackUrl })}
          className="w-full flex items-center justify-center gap-3 py-3 px-4
                     border border-gray-300 rounded-xl hover:bg-gray-50
                     transition-colors font-medium"
        >
          {/* Google SVG icon */}
          <svg className="w-5 h-5" viewBox="0 0 24 24">
            <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92..."/>
          </svg>
          Đăng nhập với Google
        </button>
      </div>
    </div>
  )
}

export default function LoginPage() {
  return (
    <Suspense>
      <LoginContent />
    </Suspense>
  )
}
```

---

## Pending Role Page — app/pending-role/page.tsx

Hiển thị khi user đã login nhưng chưa có role (nếu dùng auto-register):

```tsx
export default function PendingRolePage() {
  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="max-w-md text-center p-8">
        <h1 className="text-2xl font-bold mb-4">Chờ phê duyệt</h1>
        <p className="text-gray-600">
          Tài khoản của bạn đang chờ được phân quyền. 
          Vui lòng liên hệ admin để được cấp quyền.
        </p>
      </div>
    </div>
  )
}
```

---

## Session Object Structure

```typescript
// session.user sau khi login thành công
{
  id:          "uuid-from-db",
  email:       "user@gmail.com",
  name:        "Nguyen Van A",
  image:       "https://lh3.googleusercontent.com/...",
  primaryRole: "ADMIN",          // Role cao nhất theo ROLE_PRIORITY
  userRoles: [
    { role: "ADMIN", scopeType: "SYSTEM", scopeId: null },
    // Có thể có nhiều roles
    { role: "EDITOR", scopeType: "CUSTOM", scopeId: "project-uuid" },
  ]
}
```

---

## Trouble-shooting

```
❓ 401 mặc dù đã login
→ Kiểm tra AUTH_SECRET có đúng không
→ Session expired? (mặc định 30 ngày)
→ NEXTAUTH_URL có đúng domain không

❓ Redirect loop /login
→ PUBLIC_ROUTES trong middleware.ts có bao gồm '/api/auth' không?

❓ Email đúng nhưng vẫn bị not_found
→ Kiểm tra users table có email này không (lowercase!)
→ Kiểm tra isActive = true

❓ Role không update sau khi admin gán
→ JWT không tự refresh — user cần đăng xuất và đăng nhập lại
→ Hoặc implement force-refresh: gọi refreshTokenFromDB khi detect role change

❓ Google redirect URI mismatch
→ Authorized redirect URIs phải match CHÍNH XÁC:
   {NEXTAUTH_URL}/api/auth/callback/google
```
