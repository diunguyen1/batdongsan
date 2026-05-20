# UI Styles Catalog

**Nguồn:** nextlevelbuilder/ui-ux-pro-max-skill — 67 styles database
**Cài đặt để dùng script search:** Xem `ecosystem-links.md`

## Cách đọc file này

Tìm style phù hợp với product type → xem Key Effects và Anti-patterns.
Mỗi style có `Best For`, `Avoid For`, `Key CSS`, và `Anti-patterns`.

---

## General Styles (Top 25 phổ biến nhất)

### 1. Minimalism & Swiss Style
**Best For:** Enterprise SaaS, dashboards, documentation, developer tools
**Avoid For:** Entertainment, gaming, children's apps
**Mood:** Clean, functional, professional, trustworthy

```css
/* Key CSS */
--radius: 4px;
--shadow: none;
--border: 1px solid #E5E7EB;
font-family: 'Inter', sans-serif;
/* Lots of whitespace, strict grid, limited color */
```
**Anti-patterns:** Decorative elements, gradients, rounded corners > 8px, drop shadows

---

### 2. Neumorphism
**Best For:** Health/wellness apps, meditation, premium productivity
**Avoid For:** Text-heavy content, data tables (contrast issues)
**Mood:** Soft, tactile, calming

```css
background: #E0E5EC;
box-shadow: 6px 6px 12px #B8BEC7, -6px -6px 12px #FFFFFF;
border-radius: 12px;
/* WCAG WARNING: Check contrast carefully */
```
**Anti-patterns:** Low contrast text, usar em dark backgrounds, complex layouts

---

### 3. Glassmorphism
**Best For:** Modern SaaS, financial dashboards, creative tools
**Avoid For:** Text-heavy pages (legibility issues)
**Mood:** Modern, premium, depth

```css
background: rgba(255, 255, 255, 0.15);
backdrop-filter: blur(20px);
-webkit-backdrop-filter: blur(20px);
border: 1px solid rgba(255, 255, 255, 0.2);
border-radius: 16px;
/* Cần background image/gradient phía sau */
```
**Anti-patterns:** Too many glass layers (performance), no fallback for no-blur browsers

---

### 4. Brutalism
**Best For:** Design portfolios, artistic projects, unconventional brands
**Avoid For:** Healthcare, finance, government, elderly users
**Mood:** Raw, bold, unapologetic, memorable

```css
border: 3px solid #000000;
box-shadow: 4px 4px 0px #000000;
border-radius: 0px;
font-family: 'Arial', sans-serif;
/* High contrast, asymmetric layouts OK */
```
**Anti-patterns:** Subtlety, smooth animations, soft colors

---

### 5. Glassmorphism Dark (Dark Mode)
**Best For:** Coding platforms, night-mode apps, OLED screens
**Avoid For:** Apps used in bright sunlight primarily
**Mood:** Focused, premium, developer-friendly

```css
background: #0F0F0F;
--surface: rgba(255, 255, 255, 0.05);
--border: rgba(255, 255, 255, 0.1);
/* Use desaturated colors, not inverted light palette */
```
**Anti-patterns:** Pure black backgrounds on non-OLED (#111827 better), Inverted light theme

---

### 6. Claymorphism
**Best For:** Educational apps, children's products, SaaS onboarding
**Avoid For:** Serious B2B, finance, enterprise
**Mood:** Playful, friendly, approachable

```css
border-radius: 20px;
box-shadow: inset -4px -4px 8px rgba(0,0,0,0.15),
            inset 4px 4px 8px rgba(255,255,255,0.4),
            8px 8px 16px rgba(0,0,0,0.2);
background: linear-gradient(145deg, #FF6B6B, #FF8E8E);
```
**Anti-patterns:** Sharp edges, dark themes, complex business data

---

### 7. Neubrutalism
**Best For:** Gen Z brands, startups, Figma-style products, creative tools
**Avoid For:** Healthcare, elderly users, luxury brands
**Mood:** Bold, playful, confident, viral

```css
border: 2px solid #000;
box-shadow: 4px 4px 0px #000;
background: #FFDE59;  /* Bold accent color */
border-radius: 8px;
/* Asymmetry and visible borders are features */
```
**Anti-patterns:** Subtlety, pastel-only palettes, no borders

---

### 8. Bento Box Grid
**Best For:** Dashboards, product feature pages, portfolios, Apple-style pages
**Avoid For:** Long-form content, simple single-purpose apps
**Mood:** Organized, modern, informative

```css
display: grid;
grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
gap: 16px;
/* Cards of varying sizes, visual hierarchy via size */
```
**Anti-patterns:** All same-size cards, no visual hierarchy, cluttered

---

### 9. Liquid Glass (Apple visionOS-inspired)
**Best For:** Premium SaaS, high-end e-commerce, Apple-ecosystem apps
**Avoid For:** Budget products, text-heavy apps
**Mood:** Premium, futuristic, tactile

```css
backdrop-filter: blur(40px) saturate(180%);
background: rgba(255, 255, 255, 0.08);
border: 1px solid rgba(255, 255, 255, 0.25);
border-radius: 24px;
```
**Anti-patterns:** Heavy use on all elements (expensive), no fallback

---

### 10. AI-Native UI
**Best For:** AI products, chatbots, copilots, LLM interfaces
**Avoid For:** Traditional business apps
**Mood:** Intelligent, clean, functional

```css
/* Streaming text areas, progress indicators, prompt boxes */
/* Minimal chrome, content-focused */
/* Subtle animations for AI "thinking" */
font-family: 'Geist', 'JetBrains Mono', monospace;  /* Code sections */
```
**Anti-patterns:** Cluttered UI, heavy gradients, AI purple/pink (overused!)

---

### 11. Soft UI Evolution
**Best For:** Modern enterprise apps, mature SaaS products
**Avoid For:** Edgy/creative brands
**Mood:** Calm, professional, approachable

```css
border-radius: 12px;
box-shadow: 0 2px 8px rgba(0,0,0,0.08), 0 1px 2px rgba(0,0,0,0.06);
border: 1px solid rgba(0,0,0,0.06);
```
**Anti-patterns:** Harsh shadows, sharp corners, high-contrast borders

---

### 12. Aurora UI
**Best For:** Modern SaaS, creative agencies, premium tools
**Avoid For:** Healthcare, government, elderly
**Mood:** Creative, vibrant, modern

```css
background: linear-gradient(135deg, #667EEA 0%, #764BA2 100%);
/* Animated gradient backgrounds */
/* High-contrast elements on gradient */
```
**Anti-patterns:** Too many gradient colors, poor text contrast on gradients

---

### 13. Retro-Futurism
**Best For:** Gaming, entertainment, music platforms, cybersecurity
**Avoid For:** Healthcare, finance, conservative brands
**Mood:** Nostalgic + futuristic, neon, CRT vibes

```css
font-family: 'Space Mono', monospace;
color: #00FF41;  /* Matrix green */
background: #0D0D0D;
text-shadow: 0 0 10px currentColor;
```
**Anti-patterns:** Actual readability problems, too much glow

---

### 14. Organic Biophilic
**Best For:** Wellness, sustainability brands, biotech
**Avoid For:** Tech, gaming, finance
**Mood:** Natural, calm, earthy

```css
border-radius: 30% 70% 70% 30% / 30% 30% 70% 70%;  /* Organic shapes */
background: #E8F5E9;
color: #2E7D32;
font-family: 'Playfair Display', serif;
```
**Anti-patterns:** Sharp edges, neon colors, dark themes

---

### 15. Dimensional Layering
**Best For:** Dashboards, card-heavy layouts, modals
**Avoid For:** Simple single-purpose apps
**Mood:** Depth, hierarchy, organized

```css
/* Multiple elevation levels */
--elevation-0: 0px;
--elevation-1: 0 2px 4px rgba(0,0,0,0.08);
--elevation-2: 0 4px 12px rgba(0,0,0,0.12);
--elevation-3: 0 8px 24px rgba(0,0,0,0.16);
```

---

## Industry-Specific Color Moods

| Industry | Primary | Accent | Background | Mood |
|----------|---------|--------|------------|------|
| SaaS/Tech | Blue #3B82F6 | Purple #8B5CF6 | White/Light | Professional |
| Fintech | Navy #1E3A5F | Gold #F59E0B | White | Trustworthy |
| Healthcare | Teal #14B8A6 | Green #10B981 | Light gray | Clean, safe |
| E-commerce | Depends | Orange/Red CTA | White | Conversion |
| Luxury | Black/Navy | Gold #D4AF37 | Cream | Premium |
| Gaming | Dark | Neon accent | Very dark | Immersive |
| Wellness/Spa | Blush #E8B4B8 | Sage #A8D5BA | Warm white | Calming |
| Education | Blue/Purple | Orange | Light | Friendly |
| Food | Warm reds | Orange/Yellow | White | Appetite |
| Legal | Navy | Gold | White | Authority |

---

## Anti-Patterns theo Industry

| Industry | TRÁNH |
|----------|-------|
| Banking/Finance | Neon colors, playful fonts, AI purple gradients |
| Healthcare | Dark themes, red as primary (confusion với error) |
| Children's | Complex layouts, small touch targets, low contrast |
| Government | Trendy styles, animations, unconventional navigation |
| Luxury | Cluttered layouts, bright neons, cheap-looking fonts |
| SaaS Dashboard | Decorative animations, inconsistent spacing |
