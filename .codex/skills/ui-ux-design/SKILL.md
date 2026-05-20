---
name: ui-ux-design
description: >
  UI/UX design guidance for building professional interfaces. Use when asked to:
  design a page, create UI components, choose colors, fonts, layout, spacing,
  review UI quality, fix UX issues, make responsive design, add animations,
  design forms, dashboards, landing pages, mobile apps, or when user mentions:
  figma, design system, typography, color palette, glassmorphism, minimalism,
  brutalism, accessibility, WCAG, responsive, mobile-first, dark mode, UI style,
  UX review, "make it look better", "improve the design", "choose a style".
  Also trigger when building React/Next.js/Vue/Tailwind components where
  visual quality matters.
---

# UI/UX Design

Hướng dẫn thiết kế giao diện chuyên nghiệp: từ chọn style, màu sắc, typography
đến accessibility, animation, và responsive design.

## Khi nào dùng

- Thiết kế page mới (landing page, dashboard, admin, mobile app)
- Tạo/refactor UI components
- Chọn màu sắc, font, spacing, layout
- Review UI về UX, accessibility, visual consistency
- "Trông chưa chuyên nghiệp" nhưng không biết lý do

## Khi KHÔNG dùng

- Pure backend, API, database — không liên quan visual
- Performance không liên quan UI
- Infrastructure / DevOps

> **Nguyên tắc:** Nếu task thay đổi *cách một thứ trông như thế nào, dùng như thế nào,
> di chuyển như thế nào* → dùng skill này.

---

## Quy trình 4 bước

### Bước 1 — Phân tích yêu cầu

Trước khi design, extract:
```
Product type:  SaaS / e-commerce / portfolio / healthcare / fintech / ...
Audience:      B2B professional / B2C consumer / Gen Z / elderly / ...
Tone:          minimal, playful, luxury, bold, calm, vibrant, ...
Stack:         React + Tailwind / Next.js / Vue / HTML / mobile / ...
Constraints:   brand colors, existing design system, accessibility level
```

### Bước 2 — Chọn Design System

Dựa vào product type, chọn style phù hợp (xem bảng `references/styles-catalog.md`):

| Nếu là... | Style phù hợp |
|-----------|---------------|
| SaaS / Dashboard | Minimalism, Glassmorphism, Bento Grid, Soft UI |
| Fintech / Banking | Minimalism, Clean Corporate — **tránh** neon/gradient |
| Healthcare | Accessible & Ethical, Soft UI, Neumorphism |
| E-commerce Luxury | Liquid Glass, Exaggerated Minimalism, Skeuomorphism |
| Gaming / Crypto | Cyberpunk, Dark Mode, HUD/Sci-Fi, Vibrant |
| Portfolio / Agency | Brutalism, Neubrutalism, Motion-Driven, Anti-Polish |
| Wellness / Spa | Neumorphism, Organic Biophilic, Nature Distilled |
| Education | Claymorphism, Inclusive Design, Flat Design |
| Gen Z Brand | Y2K, Gen Z Chaos, Neubrutalism, Memphis |

→ Sau khi chọn style, xác định: màu sắc, font pairing, key effects.

### Bước 3 — Áp dụng UX Rules (theo priority)

Xem checklist đầy đủ bên dưới. Thứ tự ưu tiên:
1. Accessibility (CRITICAL)
2. Touch & Interaction (CRITICAL)
3. Performance
4. Style & Consistency
5. Layout & Responsive
6. Typography & Color
7. Animation
8. Forms & Feedback

### Bước 4 — Pre-delivery Checklist

```
[ ] Không dùng emoji làm icon (dùng SVG: Heroicons / Lucide)
[ ] cursor-pointer trên mọi clickable element
[ ] Hover states với smooth transition (150–300ms)
[ ] Text contrast tối thiểu 4.5:1 (light mode)
[ ] Focus states visible cho keyboard navigation
[ ] prefers-reduced-motion được respected
[ ] Responsive: 375px, 768px, 1024px, 1440px
[ ] Không có horizontal scroll trên mobile
[ ] Loading states cho async operations
[ ] Error states với message rõ ràng
```

---

## UX Rules — Priority Checklist

### 1. Accessibility (CRITICAL)

```
✓ Contrast ratio ≥ 4.5:1 normal text, ≥ 3:1 large text (WCAG AA)
✓ Alt text cho meaningful images
✓ aria-label cho icon-only buttons
✓ Tab order khớp visual order
✓ Heading hierarchy tuần tự h1→h6, không skip level
✓ Không chỉ dùng màu để convey information (thêm icon/text)
✓ prefers-reduced-motion: giảm/tắt animation
✓ Skip-to-main link cho keyboard users
✓ Focus rings visible (2–4px, không remove outline)
✓ Support Dynamic Type / system text scaling
```

### 2. Touch & Interaction (CRITICAL)

```
✓ Min touch target: 44×44pt (Apple) / 48×48dp (Material)
✓ Khoảng cách giữa touch targets: ≥ 8px
✓ Không chỉ dùng hover — dùng click/tap cho primary actions
✓ Disable button trong async, hiện spinner
✓ Visual feedback trong vòng 100ms khi tap
✓ touch-action: manipulation (giảm 300ms tap delay)
✓ Tránh horizontal swipe trên main content
✓ Primary touch targets tránh xa edges/notch/gesture bar
```

### 3. Layout & Responsive

```css
/* Mobile-first breakpoints */
/* 375px  — mobile (default) */
/* 768px  — tablet */
/* 1024px — laptop */
/* 1440px — desktop */

/* Spacing scale (4pt/8dp system) */
gap: 4px | 8px | 12px | 16px | 24px | 32px | 48px | 64px

/* Max content width */
max-width: 1280px;   /* max-w-7xl */
margin: 0 auto;

/* Line length control */
max-width: 65ch;     /* body text */

/* Z-index scale */
:root {
  --z-base: 0;
  --z-dropdown: 10;
  --z-sticky: 20;
  --z-overlay: 40;
  --z-modal: 100;
  --z-toast: 1000;
}
```

### 4. Typography

```css
/* Type scale */
--text-xs:   12px;
--text-sm:   14px;
--text-base: 16px;   /* Minimum body — iOS auto-zoom dưới 16px */
--text-lg:   18px;
--text-xl:   20px;
--text-2xl:  24px;
--text-3xl:  32px;
--text-4xl:  40px;

/* Line height */
line-height: 1.5;    /* body */
line-height: 1.2;    /* headings */

/* Font weight hierarchy */
--fw-regular: 400;   /* body */
--fw-medium:  500;   /* labels, captions */
--fw-bold:    600;   /* headings */
/* Không dùng 700+ — quá heavy với nhiều fonts */

/* Letter spacing */
/* Không thay đổi letter-spacing cho body text */
letter-spacing: 0.05em;  /* uppercase labels chỉ */
```

### 5. Color

```css
/* Semantic color tokens — KHÔNG dùng raw hex trong components */
:root {
  --color-primary:    #3B82F6;
  --color-secondary:  #8B5CF6;
  --color-success:    #10B981;
  --color-warning:    #F59E0B;
  --color-error:      #EF4444;
  --color-surface:    #FFFFFF;
  --color-surface-2:  #F9FAFB;
  --color-on-surface: #111827;
  --color-muted:      #6B7280;
  --color-border:     #E5E7EB;
}

/* Dark mode — desaturate, không invert */
@media (prefers-color-scheme: dark) {
  :root {
    --color-surface:    #111827;
    --color-surface-2:  #1F2937;
    --color-on-surface: #F9FAFB;
    --color-border:     #374151;
  }
}
```

**Anti-patterns màu sắc:**
```
❌ AI purple/pink gradient (overused, generic)
❌ Gray text trên gray background
❌ Bright neon cho banking/healthcare
❌ Chỉ dùng màu để phân biệt error/success (thêm icon)
```

### 6. Animation

```css
/* Duration */
/* 150ms  — micro (hover, toggle) */
/* 200ms  — standard transition */
/* 300ms  — modal open, page element */
/* 400ms  — complex layout change */
/* Không > 500ms */

/* Easing */
/* Enter:  ease-out (cubic-bezier(0, 0, 0.2, 1)) */
/* Exit:   ease-in  (cubic-bezier(0.4, 0, 1, 1)) */
/* Đừng dùng linear cho UI transitions */

/* Chỉ animate: transform, opacity */
/* KHÔNG animate: width, height, top, left */

/* Reduced motion */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}

/* Exit nhanh hơn enter (~60–70%) */
/* Enter: 300ms, Exit: 200ms */
```

### 7. Forms & Feedback

```
✓ Visible label cho mọi input (không chỉ placeholder)
✓ Error message gần field — không chỉ ở top
✓ Validate on blur, không on keystroke
✓ Show loading → success/error sau submit
✓ Confirm trước destructive actions
✓ Empty states có message và action rõ ràng
✓ Auto-dismiss toast sau 3–5s
✓ Password field có show/hide toggle
✓ input type phù hợp (email, tel, number)
✓ Required fields có dấu hiệu rõ (*)
```

---

## Font Pairings — Quick Reference

| Mood | Heading | Body | Google Fonts |
|------|---------|------|--------------|
| Professional SaaS | Inter | Inter | 1 font, weights |
| Elegant Luxury | Cormorant Garamond | Montserrat | 2 fonts |
| Modern Tech | Space Grotesk | Inter | 2 fonts |
| Friendly App | Plus Jakarta Sans | Plus Jakarta Sans | 1 font |
| Editorial | Playfair Display | Source Serif Pro | 2 fonts |
| Bold Agency | Syne | Syne | 1 font |
| Minimalist | DM Serif Display | DM Sans | 2 fonts |
| Humanist | Fraunces | Nunito | 2 fonts |

→ Xem đầy đủ 57 font pairings: `references/typography-pairings.md`

---

## Tham khảo mở rộng

Chi tiết trong `references/`:
- `styles-catalog.md` — 67 UI styles, khi nào dùng, anti-patterns
- `typography-pairings.md` — 57 font combinations với Google Fonts URLs
- `ecosystem-links.md` — Tài nguyên GitHub, tools, design systems để nghiên cứu thêm

---

## Anti-patterns phổ biến nhất

```
❌ Emoji làm icon → dùng Heroicons / Lucide SVG
❌ Remove focus rings → accessibility fail
❌ Hover-only interactions → mobile không có hover
❌ Placeholder làm label → label biến mất khi type
❌ Error chỉ ở top form → user không biết field nào sai
❌ Button không disable khi loading → double submit
❌ Animate width/height → layout thrash, janky
❌ Z-index random (999, 9999) → stacking context hell
❌ Fixed px widths → break trên mobile
❌ AI purple gradient mọi thứ → generic, overused
```
