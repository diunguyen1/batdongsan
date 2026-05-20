# Typography Pairings Reference

**Nguồn:** nextlevelbuilder/ui-ux-pro-max-skill — 57 font pairings database

## Nguyên tắc chọn font

```
1. Không quá 2 font families trong 1 project
2. Contrast personality: Serif heading + Sans body (hoặc ngược lại)
3. Similar x-height = dễ pair
4. Test ở nhiều sizes trước khi quyết định
5. Luôn fallback: font-family: 'Inter', -apple-system, sans-serif
```

---

## Top 20 Font Pairings theo Mood

### Professional / SaaS

**1. Inter + Inter** — 1 font solution
```css
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
h1, h2, h3 { font-family: 'Inter'; font-weight: 700; }
body        { font-family: 'Inter'; font-weight: 400; }
```
*Best for:* Dashboards, admin panels, B2B SaaS — neutral, highly legible

**2. Plus Jakarta Sans + Plus Jakarta Sans** — 1 font, modern
```css
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
```
*Best for:* Startup landing pages, modern SaaS, fintech

**3. DM Serif Display + DM Sans** — editorial + modern
```css
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@400;500;600&display=swap');
h1, h2 { font-family: 'DM Serif Display'; }
body   { font-family: 'DM Sans'; }
```
*Best for:* Minimalist products, startup with editorial feel

---

### Elegant / Luxury

**4. Cormorant Garamond + Montserrat** — classic editorial
```css
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,600;1,400&family=Montserrat:wght@300;400;500&display=swap');
h1, h2 { font-family: 'Cormorant Garamond'; font-style: italic; }
body   { font-family: 'Montserrat'; font-weight: 300; letter-spacing: 0.02em; }
```
*Best for:* Luxury brands, beauty, wellness, spa, fashion

**5. Playfair Display + Source Serif Pro** — editorial, premium
```css
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;1,400&family=Source+Serif+4:wght@400;600&display=swap');
```
*Best for:* Publishing, editorial, legal, architecture

**6. Libre Baskerville + Libre Franklin** — scholarly
```css
@import url('https://fonts.googleapis.com/css2?family=Libre+Baskerville:ital,wght@0,400;0,700;1,400&family=Libre+Franklin:wght@400;500&display=swap');
```
*Best for:* Academic, legal, healthcare, news

---

### Bold / Agency / Creative

**7. Syne + Syne** — geometric, distinctive
```css
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&display=swap');
```
*Best for:* Creative agencies, portfolios, bold brands

**8. Space Grotesk + Space Grotesk** — techie, modern
```css
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&display=swap');
```
*Best for:* Tech products, developer tools, crypto (không overuse!)

**9. Clash Display + Cabinet Grotesk** — Gen Z, bold
```css
/* Variable fonts — load từ bunny fonts hoặc local */
/* https://www.fontshare.com/fonts/clash-display */
/* https://www.fontshare.com/fonts/cabinet-grotesk */
```
*Best for:* Gen Z brands, agencies, music platforms

**10. Bebas Neue + Barlow** — impact
```css
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Barlow:wght@400;500&display=swap');
```
*Best for:* Sports brands, fitness, bold campaigns

---

### Friendly / Consumer App

**11. Nunito + Nunito** — rounded, friendly
```css
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;500;600;700;800&display=swap');
```
*Best for:* Education apps, children's products, food delivery

**12. Poppins + Poppins** — popular, geometric
```css
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
```
*Best for:* General consumer apps, ecommerce, lifestyle

**13. Figtree + Figtree** — modern rounded
```css
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&display=swap');
```
*Best for:* Startup, modern SaaS, productivity apps

---

### Technical / Developer

**14. JetBrains Mono + Inter** — code + UI
```css
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Inter:wght@400;500;600&display=swap');
code, pre { font-family: 'JetBrains Mono'; }
body      { font-family: 'Inter'; }
```
*Best for:* Developer tools, coding platforms, documentation

**15. Geist + Geist** — Vercel's font, modern neutral
```css
/* https://vercel.com/font — Geist là Vercel open source */
```
*Best for:* Developer products, AI tools, modern SaaS

---

### Humanist / Warm

**16. Fraunces + Nunito** — character + friendly
```css
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,700&family=Nunito:wght@400;600&display=swap');
```
*Best for:* Food brands, organic products, lifestyle

**17. Lora + Source Sans 3** — literary, warm
```css
@import url('https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,600;1,400&family=Source+Sans+3:wght@400;600&display=swap');
```
*Best for:* Blog, content platforms, reading apps

**18. Merriweather + Open Sans** — classic readable combo
```css
@import url('https://fonts.googleapis.com/css2?family=Merriweather:ital,wght@0,700;1,400&family=Open+Sans:wght@400;600&display=swap');
```
*Best for:* General purpose, news, content

---

### Experimental / Branding

**19. Unbounded + Outfit** — futuristic, geometric
```css
@import url('https://fonts.googleapis.com/css2?family=Unbounded:wght@400;700;900&family=Outfit:wght@400;500&display=swap');
```
*Best for:* Web3, NFT, AI brands, gaming

**20. Monument Extended + Inter** — ultra bold
```css
/* Monument Extended: https://www.fontshare.com/fonts/monument-extended */
body { font-family: 'Inter'; }
```
*Best for:* High-impact landing pages, agency showcases

---

## Variable Font Resources (free)

```
Fontshare.com — Clash Display, Cabinet Grotesk, Satoshi, General Sans...
Bunny Fonts (bunny.net/fonts) — GDPR-compliant Google Fonts mirror
Google Fonts Variable — https://fonts.google.com/?vfonly=true
Font Source (fontsource.org) — npm install approach
```

---

## Font Loading Best Practices

```html
<!-- 1. Preconnect để giảm latency -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>

<!-- 2. font-display: swap — tránh invisible text (FOIT) -->
<!-- (Đã include trong Google Fonts URL khi thêm &display=swap) -->

<!-- 3. Chỉ preload critical font (heading font) -->
<link rel="preload" as="font" type="font/woff2"
      href="/fonts/inter-var.woff2" crossorigin>

<!-- 4. Subset nếu dùng Latin only -->
<!-- Thêm &subset=latin vào Google Fonts URL -->
```

```css
/* 5. System font fallback stack */
font-family: 'Inter', -apple-system, BlinkMacSystemFont,
             'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
```

## Type Scale Implementation (Tailwind)

```javascript
// tailwind.config.js
module.exports = {
  theme: {
    extend: {
      fontSize: {
        'xs':   ['12px', { lineHeight: '1.5' }],
        'sm':   ['14px', { lineHeight: '1.5' }],
        'base': ['16px', { lineHeight: '1.6' }],
        'lg':   ['18px', { lineHeight: '1.5' }],
        'xl':   ['20px', { lineHeight: '1.4' }],
        '2xl':  ['24px', { lineHeight: '1.3' }],
        '3xl':  ['32px', { lineHeight: '1.2' }],
        '4xl':  ['40px', { lineHeight: '1.1' }],
        '5xl':  ['48px', { lineHeight: '1.05' }],
      },
    }
  }
}
```
