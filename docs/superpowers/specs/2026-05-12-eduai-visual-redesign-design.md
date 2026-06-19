# EduAI — Visual Redesign Spec

**Date:** 2026-05-12
**Owner:** Chouaib
**Scope:** Refonte complète de l'identité visuelle du frontend EduAI.

## Goal

Donner à EduAI une identité visuelle "Dark Tech moderne" qui impressionne un jury de soutenance PFA. Le redesign doit transmettre **rigueur technique + IA générative + UX 2026**.

## Direction visuelle retenue

**Dark Tech** (style Vercel/Linear) avec :

- **Palette accent** : Violet (`#a78bfa`) → Cyan (`#22d3ee`) en gradient
- **Background dark** : `#0a0e1a` (base) avec layers translucides
- **Glassmorphism** sur sidebar et cards (background + backdrop-filter blur)
- **Glow effects** subtils sur boutons primary et progress bars
- **Theme toggle** dark/light avec persistance localStorage
- **Pas d'emojis décoratifs** dans le contenu (les emojis sont autorisés uniquement comme icônes fonctionnelles dans les menus / labels d'état)

## Design tokens (CSS variables)

```css
/* Dark theme (defaut) */
--bg-base: #0a0e1a;
--bg-elevated: rgba(255,255,255,0.02);
--bg-elevated-hover: rgba(255,255,255,0.04);
--border-subtle: rgba(255,255,255,0.06);
--border-strong: rgba(255,255,255,0.10);
--text-primary: #f9fafb;
--text-secondary: #9ca3af;
--text-tertiary: #6b7280;

--primary: #a78bfa;          /* violet */
--primary-soft: rgba(167,139,250,0.15);
--accent: #22d3ee;            /* cyan */
--accent-soft: rgba(34,211,238,0.15);
--success: #10b981;
--warning: #fbbf24;
--danger: #ef4444;

--gradient-primary: linear-gradient(135deg, #a78bfa 0%, #22d3ee 100%);
--gradient-primary-soft: linear-gradient(135deg, rgba(167,139,250,0.12), rgba(34,211,238,0.05));

--shadow-glow-primary: 0 0 20px rgba(167,139,250,0.3);
--shadow-card: 0 4px 12px rgba(0,0,0,0.3);

--radius-sm: 8px;
--radius: 12px;
--radius-lg: 16px;

--font-sans: 'Inter', system-ui, -apple-system, sans-serif;
--font-mono: 'JetBrains Mono', ui-monospace, monospace;

/* Light theme — override via [data-theme="light"] */
```

## Composants à redesigner

### 1. Sidebar
- Background glassmorphism (`background: rgba(255,255,255,0.02)` + `backdrop-filter: blur(20px)`)
- Logo EduAI avec icône gradient + texte avec gradient sur "AI"
- Section label "MENU" en uppercase tracking
- Items : padding `10px 12px`, radius `10px`, hover state subtle
- Item actif : background gradient subtle + border 1px gradient
- Bloc user en bas dans une "card flottante"

### 2. Topbar
- Greeting structuré : eyebrow "BIENVENUE DE RETOUR" en uppercase + Nom en H1 avec gradient
- Boutons icônes pour theme toggle + logout
- **Pas d'emoji ✨ ou autres décoratifs** dans le greeting

### 3. Stat Cards
- Background : gradient soft de la couleur d'accent + 1px border de la même couleur
- Halo lumineux (radial-gradient) dans le coin supérieur droit
- Label uppercase + valeur grosse + delta avec icône `↑` ou `↓`
- 4 variants : violet (primary), cyan (modules), emerald (score), amber (temps)

### 4. AI Alert Banner (Agent Diagnostic)
- Bande gauche gradient (3px verticale)
- Icône robot dans cercle gradient
- Eyebrow + message
- Badges niveau / risque alignés à droite

### 5. Mastery Bars
- Card contenante en `bg-elevated`
- Sous-cards par domaine avec border subtle
- Progress bars 6px de haut avec gradient + glow box-shadow

### 6. Recommendations / Course Cards
- Background `bg-elevated`
- Hover lift (`translateY(-2px)`) + border devient gradient
- Match percentage en badge gradient

### 7. Theme Toggle
- Bouton icône dans la topbar (`🌙` / `☀️`)
- Persistance dans `localStorage['theme']`
- Au chargement : récupération de la valeur, fallback `dark`
- Classe `data-theme="light"` sur `<html>` pour switcher

### 8. Auth pages (login / register)
- Form centré avec card glassmorphism
- Logo EduAI grand en haut
- Inputs custom : background dark + border subtle + focus state avec border accent
- Bouton submit gradient primary avec glow on hover

### 9. Quiz page
- Question card grande avec numéro de question en eyebrow
- Options en boutons custom avec hover scale + border accent on hover
- Feedback success / error avec backgrounds glassmorphism colorés

### 10. Modal (résumé adaptatif + course content externe)
- Backdrop dark blur
- Modal card glassmorphism
- Headers avec gradient sur titres importants

## Files affectés

### CSS principal (rewrite complet)
- `frontend/assets/css/main.css` — refonte totale en CSS variables + composants

### HTML — adjustments des classes pour cohérence
- `frontend/pages/login.html`
- `frontend/pages/register.html`
- `frontend/pages/dashboard_apprenant.html`
- `frontend/pages/dashboard_formateur.html`
- `frontend/pages/dashboard_admin.html`
- `frontend/pages/cours.html`
- `frontend/pages/cours_detail.html`
- `frontend/pages/cours_externes.html`
- `frontend/pages/quiz.html`
- `frontend/index.html`

### JS — ajout du theme toggle
- `frontend/assets/js/theme.js` (nouveau) — gère le toggle + persistance
- Inclusion dans toutes les pages

## Animations / micro-interactions

- **Transitions** : 200ms `cubic-bezier(0.16, 1, 0.3, 1)` sur tous les hovers
- **Hover cards** : translateY(-2px) + border devient gradient
- **Progress bars** : transition width 600ms ease
- **Page load** : fade-in subtle (300ms) sur main content
- **Modal** : fade + scale léger (0.96 → 1.0) à l'ouverture

## Browser support cible

- Chrome / Edge / Firefox / Safari récents (2024+)
- Backdrop-filter supporté (graceful degradation : just darker bg)
- CSS variables natives
- Pas d'IE / pas de polyfills

## Non-objectifs (out of scope)

- Pas de refonte des routes / endpoints API
- Pas de migration vers un framework JS (React, Vue) — on garde vanilla
- Pas de remplacement de Bootstrap (mais on override avec nos variables CSS)
- Pas d'animations chargées type Lottie / WebGL
- Pas de redesign du chatbot widget (déjà OK)

## Critères de succès

1. **Visual coherence** : tous les pages partagent la même identité (sidebar, couleurs, typo)
2. **Theme toggle** fonctionnel et persistant
3. **Accessibilité** : contraste suffisant (WCAG AA minimum) en dark et light
4. **Performance** : pas de régression — pages se chargent en < 200ms (hors LLM)
5. **Wow factor** : un jury qui ouvre la démo doit dire "wow" dans les 3 secondes
6. **Pas de regression fonctionnelle** : toutes les features existantes continuent de marcher

## Implementation strategy

1. Réécrire `main.css` avec CSS variables (theme dark par défaut + override light)
2. Créer `theme.js` pour le toggle + persistance
3. Ajuster les classes des pages HTML pour bénéficier des nouveaux composants
4. QA visuel page par page

## References

- Vercel design system (https://vercel.com/design)
- Linear app UI
- Stripe dashboard
- Anthropic console

## Validé avec l'utilisateur

- ✅ Direction Dark Tech (option A des mockups initiaux)
- ✅ Palette Violet → Cyan (option 1 du palette picker)
- ✅ Theme toggle dark/light (vs dark only)
- ✅ Pas d'emoji décoratif dans le greeting
- ✅ Maquette dashboard apprenant approuvée
