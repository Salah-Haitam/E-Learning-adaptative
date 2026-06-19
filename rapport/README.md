# Rapport PFA EduAI — Overleaf

## Comment compiler sur Overleaf

1. Va sur [overleaf.com](https://www.overleaf.com) → **New Project → Blank Project**
2. Nomme le projet `EduAI-Rapport-PFA`
3. **Supprime** le `main.tex` que Overleaf crée par défaut
4. **Upload** ces deux fichiers :
   - `main.tex`
   - `references.bib`
5. **Menu → Settings → Compiler** : choisir **`pdfLaTeX`** (par défaut)
6. **Menu → Settings → Main document** : choisir **`main.tex`**
7. Clique **"Recompile"**

⚠️ **Important** : la première compilation peut afficher des avertissements sur la
bibliographie. Lance la compilation **deux fois de suite** pour que `biber`
résolve les références.

## Structure générée

Le rapport produit ~35-45 pages avec :
- Page de garde
- Remerciements
- Résumé / Abstract
- Table des matières + liste des tableaux
- Introduction générale
- Chapitre 1 : Contexte et état de l'art
- Chapitre 2 : Analyse et conception
- Chapitre 3 : Réalisation technique
- Chapitre 4 : Tests et évaluation
- Conclusion générale
- Bibliographie (13 références)
- Annexes (comptes démo, endpoints API, JSON exemples)

## À personnaliser

Cherche ces marqueurs et remplace par tes infos :
- **Page de garde** : "Université / École d'Ingénierie" → ton école exacte
- **Page de garde** : `\today` → date de soutenance fixe si tu veux
- **Comptes démo (annexe A)** : tu peux réordonner si tu changes les credentials

## Pour ajouter des captures d'écran

1. Sur Overleaf, upload tes images dans un dossier `images/`
2. Dans `main.tex`, à l'endroit voulu :
   ```latex
   \begin{figure}[h]
   \centering
   \includegraphics[width=0.9\textwidth]{images/dashboard.png}
   \caption{Dashboard apprenant avec les barres de maîtrise par domaine}
   \label{fig:dashboard}
   \end{figure}
   ```

Captures suggérées :
- Dashboard apprenant (Alice → niveau intermédiaire)
- Modal d'ouverture de module avec résumé Claude
- Quiz adaptatif en cours (différence Bob vs Alice)
- Dashboard admin avec clusters K-Means
- Page de connexion / inscription

## Si le compilateur Overleaf échoue

Si `biber` n'est pas dispo (rare) :
- Dans **Settings → Compiler** : mets `pdfLaTeX` (et pas `LaTeX` simple)
- En fallback, tu peux remplacer la ligne :
  ```latex
  \usepackage[backend=biber,style=ieee,sorting=none]{biblatex}
  ```
  par :
  ```latex
  \usepackage[backend=bibtex,style=ieee,sorting=none]{biblatex}
  ```

## Estimation de pages

| Section | Pages |
|---|---|
| Pages liminaires (garde, remerciements, résumé, TDM) | 5-6 |
| Introduction générale | 2 |
| Chapitre 1 (état de l'art) | 5-6 |
| Chapitre 2 (analyse) | 6-7 |
| Chapitre 3 (réalisation) | 9-11 |
| Chapitre 4 (tests/évaluation) | 4-5 |
| Conclusion | 2 |
| Bibliographie + annexes | 4-5 |
| **TOTAL** | **~37-44 pages** |
