# Conteúdo para adicionar no notebook `tp1.ipynb`

> **Importante:** No TP1 todos os códigos Python já vêm prontos no notebook original. Você **não precisa adicionar nenhuma célula de código** — basta renomear a cópia do notebook para `tp1_rapport_ZAMPIROLLI_TAN.ipynb` e colar os blocos abaixo nas **8 células Markdown** marcadas com `À compléter` / `Réponse question ...`.

---

## 1. Célula do Binôme (`À compléter`)

Substitua o conteúdo da célula vermelha (`alert-danger`) por (lembre de preencher seu grupo e, se quiser, os primeiros nomes):

```markdown
<div class="alert alert-danger" style="margin-top: 0px">

**Binôme**

Compte-rendu rédigé par **ZAMPIROLLI** et **TAN**, groupe **...**, 2026-2027.

</div>
```

---

## 2. Célula `Réponse question 1`

```markdown
<div class="alert alert-warning" style="margin-top: 0px">
Réponse question 1:

Le signal $x(t) = \sin(2\pi f_0 t) + \sin(2\pi f_1 t)$ appartient aux classes suivantes :

- **Signal déterministe** : son évolution temporelle est entièrement connue et prévisible pour tout $t \in \mathbb{R}$ par une formule analytique explicite (par opposition à un signal aléatoire).
- **Signal à temps continu (analogique), réel et borné** : il est défini pour tout $t \in \mathbb{R}$, à valeurs réelles et borné par $|x(t)| \leq 2$ (de plus, il est impair, $x(-t) = -x(t)$, et de valeur moyenne nulle).
- **Signal à puissance moyenne finie (et d'énergie infinie)** :
  - Son énergie totale sur $\mathbb{R}$ est infinie, $E_x = \int_{-\infty}^{+\infty} |x(t)|^2\,\mathrm{d}t = +\infty$, car le signal ne décroît pas vers $0$ lorsque $|t| \to +\infty$.
  - Sa puissance moyenne totale est en revanche finie et non nulle :
    $$P_x = \lim_{T \to +\infty} \frac{1}{T} \int_{-T/2}^{T/2} |x(t)|^2\,\mathrm{d}t = \frac{1}{2} + \frac{1}{2} = 1 < +\infty,$$
    car $f_0 \neq f_1$, ce qui annule la valeur moyenne du terme croisé $2\sin(2\pi f_0 t)\sin(2\pi f_1 t)$.
- **Signal périodique (sous condition de commensurabilité des fréquences)** :
  - En général, la somme de deux sinusoïdes est **périodique si et seulement si $\frac{f_0}{f_1} \in \mathbb{Q}$** (sinon le signal est **quasi-périodique**).
  - Pour l'application numérique ($f_0 = 32$ Hz et $f_1 = 200$ Hz), on a $\frac{f_0}{f_1} = \frac{32}{200} = \frac{4}{25} \in \mathbb{Q}$. Le signal $x(t)$ est donc **périodique**, de fréquence fondamentale $f_{\text{fond}} = \mathrm{PGCD}(32, 200) = 8\text{ Hz}$ et de période fondamentale $T_0 = \frac{1}{8} = 0{,}125\text{ s}$.

</div>
```

---

## 3. Célula `Réponse question 2`

```markdown
<div class="alert alert-warning" style="margin-top: 0px">
Réponse question 2:

La période d'échantillonnage vaut $T_e = \frac{1}{F_e}$, et les $N$ échantillons sont prélevés aux instants $t_n = n T_e = \frac{n}{F_e}$ pour $n \in \{0, 1, \dots, N-1\}$.

La durée d'acquisition $T$ associée à $N$ échantillons prélevés à la fréquence $F_e$ s'exprime par :
$$T = N T_e = \frac{N}{F_e}$$
*(Remarque : l'écart entre le premier échantillon $t_0 = 0$ et le dernier échantillon $t_{N-1} = \frac{N-1}{F_e}$ vaut $\frac{N-1}{F_e}$, qui diffère de $T = \frac{N}{F_e}$ d'une période d'échantillonnage $T_e$ ; dans le code du TP, on utilise bien $N = \lceil T F_e \rceil$, soit $T = N/F_e$.)*

**Application numérique** : pour $N = 512$ échantillons et $F_e = 512\text{ Hz}$, on obtient :
$$T = \frac{512}{512} = 1\text{ s}$$
(avec le dernier échantillon prélevé à $t_{511} = \frac{511}{512} \approx 0{,}998\text{ s}$).

</div>
```

---

## 4. Célula `Réponse question 3`

```markdown
<div class="alert alert-warning" style="margin-top: 0px">
Réponse question 3:

Un **filtre RIF** (*Réponse Impulsionnelle Finie*) est un filtre numérique linéaire invariant dans le temps (LIT) dont la réponse impulsionnelle $h[n]$ est de **support fini** (elle s'annule au-delà d'un nombre fini d'échantillons). Sa relation entrée-sortie est **non récursive** :
$$y[n] = \sum_{i=0}^{I-1} b[i]\,x[n-i],$$
où la sortie $y[n]$ ne dépend que des échantillons présents et passés du signal d'entrée $x$.

Il se distingue d'un **filtre RII** (*Réponse Impulsionnelle Infinie*) sur quatre points essentiels :

1. **Récursivité et support de la réponse impulsionnelle** : un filtre RII possède une relation entrée-sortie **récursive** ($y[n] = \sum_{j=1}^{J} a[j]\,y[n-j] + \sum_{i=0}^{I-1} b[i]\,x[n-i]$), faisant intervenir les valeurs passées de la sortie (présence de pôles non nuls). Sa réponse impulsionnelle $h[n]$ est donc de **durée infinie**, contrairement à celle d'un filtre RIF.
2. **Stabilité** : un filtre RIF causal est **toujours stable** (au sens BIBO, car $\sum_{n} |h[n]| = \sum_{i=0}^{I-1} |b[i]| < +\infty$). Un filtre RII **peut être instable** : sa stabilité exige que tous ses pôles soient strictement à l'intérieur du cercle unité ($|z| < 1$), et il est sensible aux erreurs de quantification des coefficients.
3. **Linéarité de la phase** : un filtre RIF peut facilement avoir une **phase exactement linéaire** (retard de groupe constant, sans distorsion de phase) dès que ses coefficients sont symétriques ($b[i] = b[I-1-i]$) ou antisymétriques. Un filtre RII causal ne peut généralement pas avoir une phase exactement linéaire.
4. **Ordre et coût de calcul** : à gabarit équivalent (notamment pour une bande de transition étroite), un filtre RII nécessite un **ordre et un nombre total de coefficients nettement plus faibles** qu'un filtre RIF.

</div>
```

---

## 5. Célula `Réponse question 4`

```markdown
<div class="alert alert-warning" style="margin-top: 0px">
Réponse question 4:

Par définition, la réponse impulsionnelle $h[n]$ d'un filtre numérique est le signal de sortie $y[n]$ obtenu lorsque l'entrée est l'impulsion unité discrète $x[n] = \delta[n]$, définie par $\delta[0] = 1$ et $\delta[n] = 0$ pour tout $n \neq 0$.

En injectant $x[n] = \delta[n]$ dans la relation entrée-sortie du filtre RIF :
$$h[n] = y[n] = \sum_{i=0}^{I-1} b[i]\,\delta[n - i].$$

Comme $\delta[n-i] = 1$ uniquement pour $i = n$ (possible uniquement si $0 \leq n \leq I - 1$) et $0$ sinon, on obtient :
$$h[n] = \begin{cases} b[n] & \text{si } 0 \leq n \leq I - 1, \\ 0 & \text{sinon.} \end{cases}$$

Ainsi, **la réponse impulsionnelle d'un filtre RIF est directement donnée par la suite finie de ses coefficients $(b[n])_{0 \leq n \leq I-1}$** (complétée par des zéros en dehors de $\{0, \dots, I-1\}$).

</div>
```

---

## 6. Célula `Réponse question 5`

```markdown
<div class="alert alert-warning" style="margin-top: 0px">
Réponse question 5:

- **Causalité et réalisabilité du filtre RIF de Kaiser synthétisé** :
  - Le filtre synthétisé par `kaiserord` + `firwin` comporte $I = 46$ coefficients (ordre $I - 1 = 45$, paramètre de Kaiser $\beta \approx 3{,}40$). Sa réponse impulsionnelle $h[n] = b[n]$ (un sinus cardinal fenêtré, symétrique autour de $t \approx 0{,}044\text{ s}$) est non nulle uniquement sur $n \in \{0, \dots, 45\}$, soit $t \in [0\,;\, 45/512] \approx [0\,;\, 0{,}088]\text{ s}$.
  - **Causal** : **Oui**, car $h[n] = 0$ pour tout $n < 0$ (i.e. $h(t) = 0$ pour $t < 0$) ; la sortie $y[n]$ ne dépend que des échantillons présents et passés de l'entrée $x$, jamais des échantillons futurs.
  - **Réalisable** : **Oui**, car le filtre est **causal**, **stable** (tout filtre RIF est automatiquement BIBO-stable puisque $\sum_{n=0}^{45} |h[n]| < +\infty$) et de **support fini**, donc directement implémentable par une somme finie de $46$ multiplications et $45$ retards unitaires.

- **Allure de $\Gamma_y(\nu)$ et conformité au gabarit** :
  - En entrée, $\Gamma_x(\nu)$ présente deux raies très fines et de même amplitude ($\approx +17{,}0\text{ dB}$) aux deux fréquences du signal : $f_0 = 32\text{ Hz}$ (dans la bande passante $[0\,;\, w_p = 102{,}4\text{ Hz}]$) et $f_1 = 200\text{ Hz}$ (dans la bande coupée $[w_s = 128\text{ Hz}\,;\, 256\text{ Hz}]$).
  - En sortie, $\Gamma_y(\nu)$ montre que :
    1. La composante à $f_0 = 32\text{ Hz}$ est **conservée** quasi intégralement ($\Gamma_y(32\text{ Hz}) \approx +16{,}6\text{ dB}$, soit une variation négligeable de $-0{,}4\text{ dB}$ liée au régime transitoire initial sur les $45$ premiers échantillons, avec $|H(32\text{ Hz})| \approx 0{,}00\text{ dB}$).
    2. La composante à $f_1 = 200\text{ Hz}$ est **fortement atténuée**, passant de $+17{,}0\text{ dB}$ à $\approx -38{,}6\text{ dB}$, soit une atténuation effective d'environ **$55{,}6\text{ dB}$** (le gain théorique du filtre à $200\text{ Hz}$ étant $|H(200\text{ Hz})| \approx -60{,}8\text{ dB}$).
    3. Un plancher / élargissement spectral (fuite spectrale) apparaît autour de $32\text{ Hz}$ (vers $-10\text{ dB}$ près de $f_0$, puis chutant sous $-41\text{ dB}$ en bande coupée) : il provient du **régime transitoire** de mise en route du filtre causal (`lfilter` initialisé à zéro) sur la fenêtre finie de $N = 512$ échantillons.
  - **Conformité au gabarit** : Sur le signal test $x$, le filtre se comporte bien comme le passe-bas attendu : la fréquence en bande passante ($f_0 = 32\text{ Hz}$) est préservée avec un gain proche de $0\text{ dB}$ ($\in [0, 3]\text{ dB}$ à une ondulation $< 0{,}05\text{ dB}$ près) et la fréquence en bande coupée ($f_1 = 200\text{ Hz}$) est atténuée de plus de $40\text{ dB}$ ($\approx 55{,}6\text{ dB}$ sur la DSP, $60{,}8\text{ dB}$ en gain fréquentiel). *(Remarques fines : le pic résiduel à $200\text{ Hz}$ culmine à $-38{,}6\text{ dB}$ sur $\Gamma_y$ uniquement parce que le signal d'entrée a un facteur d'amplitude $10$ donnant $+17\text{ dB}$ en entrée ; par ailleurs, `firwin` place la coupure à $-6\text{ dB}$ en `ws = 128 Hz` au lieu du milieu $(w_p+w_s)/2 = 115{,}2\text{ Hz}$, si bien que $|H(\nu)|$ n'atteint strictement $-40\text{ dB}$ qu'à partir de $\approx 141\text{ Hz}$, ce qui reste largement suffisant pour $f_1 = 200\text{ Hz}$.)*

</div>
```

---

## 7. Célula `Réponse question 6`

```markdown
<div class="alert alert-warning" style="margin-top: 0px">
Réponse question 6:

- **Ordres minimums nécessaires (avec `numtaps` $= I$ impair, ordre $= I - 1$)** :
  - **`firwin` (fenêtre de Hamming)** : **$I = 63$ coefficients (ordre $62$)** — le maximum en bande coupée passe à $-43{,}7\text{ dB} \le -40\text{ dB}$ (à $I = 61$, le premier lobe vaut $-39{,}89\text{ dB}$, juste au-dessus de $-40\text{ dB}$), tandis que la bande passante reste plate autour de $0\text{ dB}$ ($[-0{,}03\,;\, +0{,}02]\text{ dB}$, sous $+3\text{ dB}$).
  - **`remez` (Parks-McClellan, norme $\ell_\infty$)** : **$I = 73$ coefficients (ordre $72$)** — le maximum en bande coupée passe sous $-40\text{ dB}$ ($-40{,}10\text{ dB}$ ; à $I = 71$, il est encore à $-39{,}97\text{ dB}$), avec une bande passante centrée sur $+4\text{ dB}$ ($[3{,}99\,;\, 4{,}01]\text{ dB}$).
  - **`firls` (moindres carrés, norme $\ell_2$)** : **$I = 89$ coefficients (ordre $88$)** — le premier lobe au bord de la bande coupée ($\nu/F_e = 0{,}25$) passe sous $-40\text{ dB}$ ($-40{,}17\text{ dB}$ ; à $I = 87$, il vaut encore $-39{,}91\text{ dB}$), avec une bande passante autour de $+4\text{ dB}$.
  - *(Remarque sur le paramétrage du notebook : `firwin` normalise la bande passante à $0\text{ dB}$ et vise $0$ linéaire en bande coupée, tandis que `amplitude_template = [4, 4, -41, -41]` impose à `firls` et `remez` une cible à $+4\text{ dB}$ en bande passante et $-41\text{ dB}$ en bande coupée, soit un écart de $45\text{ dB}$ avec une tolérance très étroite de $1\text{ dB}$ en bande coupée. À cible identique — $0\text{ dB}$ en bande passante et $0$ linéaire en bande coupée — `remez` atteindrait le gabarit dès $I \approx 45$.)*

- **Évolution de la réponse fréquentielle avec l'ordre du filtre** :
  - Lorsque l'ordre $I - 1$ augmente, la **bande de transition se rétrécit** (pente plus raide), les **ondulations en bande passante diminuent**, et l'**atténuation en bande coupée s'améliore** (lobes secondaires plus bas).
  - En contrepartie, le **nombre d'oscillations (lobes)** augmente et la **pente de la phase linéaire devient plus forte en valeur absolue**, ce qui traduit un **retard de groupe croissant** ($\tau_g = \frac{I-1}{2 F_e}$) et un coût de calcul accru.

- **Comparaison de l'allure des réponses des différents filtres** :
  - Les trois filtres RIF synthétisés sont symétriques d'ordre pair ($I$ impair, type I) et possèdent donc tous une **phase exactement linéaire** en bande passante (pas de distorsion de phase).
  - **`firwin` (Hamming)** : bande passante très plate ($0\text{ dB}$) ; en bande coupée, les lobes secondaires **décroissent rapidement** avec la fréquence (dépassant $-55$ à $-60\text{ dB}$ vers $F_e/2$), au prix d'une transition un peu moins raide à ordre donné.
  - **`firls` (moindres carrés, $\ell_2$)** : minimise l'énergie quadratique de l'erreur ; les lobes sont faibles loin des transitions, mais un **dépassement marqué (phénomène de Gibbs)** apparaît aux bords des bandes ($w_p$ et $w_s$), ce qui augmente l'ordre minimal nécessaire.
  - **`remez` (Parks-McClellan, $\ell_\infty$)** : filtre **équiondulation (*equiripple*)** : tous les lobes en bande passante et en bande coupée ont une amplitude maximale uniforme, sans pic de Gibbs aux frontières.

- **Choix du filtre le plus adapté** :
  - **Avec le paramétrage précis fourni dans le notebook**, **`firwin`** est le plus adapté : il respecte le gabarit dès **$I = 63$** (le plus petit nombre de coefficients ici), maintient un gain unitaire ($0\text{ dB}$) et assure une atténuation croissante très forte en haute fréquence.
  - **D'un point de vue général (à gabarit et pondération identiques)**, **`remez`** est le filtre RIF **optimal au sens minimax ($\ell_\infty$)** : en éliminant le phénomène de Gibbs et en répartissant uniformément l'erreur maximale, il minimise l'ordre requis (donc le coût de calcul et le retard). À cible égale dans cette animation, `remez` ($I = 73$) surpasse d'ailleurs nettement `firls` ($I = 89$).

</div>
```

---

## 8. Célula `Réponse question 7`

```markdown
<div class="alert alert-warning" style="margin-top: 0px">
Réponse question 7:

- **Comparaison de l'allure de la réponse fréquentielle en amplitude des filtres RII** :
  - **Butterworth (`butter`, ordre $14$, $I = 15,\, J = 15$)** : réponse **strictement monotone et maximalement plate** (*maximally flat*), sans aucune ondulation ni en bande passante ni en bande coupée. Sa transition est la plus douce des quatre filtres RII, ce qui impose l'ordre le plus élevé parmi eux.
  - **Chebyshev de type I (`cheby1`, ordre $7$, $I = 8,\, J = 8$ effectifs ; $I = 9,\, J = 9$ affichés via `sos2tf`)** : présente des **ondulations régulières (équiondulation) en bande passante** (entre $0\text{ dB}$ et $-4\text{ dB}$ ici), mais une réponse **monotone** et rapidement décroissante en bande coupée. Cette ondulation en bande passante permet de diviser l'ordre par deux par rapport à Butterworth.
  - **Chebyshev de type II (`cheby2`, ordre $7$, $I = 8,\, J = 8$ effectifs ; $I = 9,\, J = 9$ affichés via `sos2tf`)** : comportement dual de Chebyshev I : réponse **plate et monotone en bande passante**, et **ondulations (équiondulation) en bande coupée** (avec zéros de transmission / encoches profondes), plafonnées sous $-40\text{ dB}$.
  - **Elliptique / de Cauer (`ellip`, ordre $4$, $I = 5,\, J = 5$)** : autorise des **ondulations (équiondulation) simultanément en bande passante et en bande coupée** (avec zéros de transmission en bande coupée). C'est le filtre qui offre la **transition la plus raide** à ordre donné, et donc l'**ordre minimal** ($4$ seulement).

- **Comparaison de l'ordre de grandeur du nombre total de coefficients (RII vs RIF)** :
  - **Filtres RII** : le nombre total de coefficients $I + J$ vaut **$10$** pour `ellip` ($5 + 5$), **$16$** (ou $18$ avec le zéro de padding de `sos2tf`) pour `cheby1` et `cheby2`, et **$30$** pour `butter` ($15 + 15$) — soit un ordre de grandeur de **$10$ à $30$ coefficients**.
  - **Filtres RIF (question 6)** : il fallait **$63$ à $89$ coefficients** ($63$ pour `firwin`, $73$ pour `remez`, $89$ pour `firls`).
  - Les filtres RII nécessitent donc **3 à 8 fois moins de coefficients** que les filtres RIF pour respecter le même gabarit (et jusqu'à un facteur $\sim 6$ à $9$ entre le filtre elliptique et les filtres RIF).

- **Conclusion sur l'intérêt (et les compromis) des filtres RII** :
  - **Intérêt majeur** : grâce à leur structure récursive (présence de pôles en plus des zéros), les filtres RII permettent de satisfaire des gabarits très sélectifs (bande de transition étroite, forte atténuation) avec un **ordre et un nombre de coefficients très réduits**. Ils offrent ainsi un **coût de calcul faible**, une **empreinte mémoire réduite** et un **retard plus faible**, idéaux pour le filtrage temps réel et les systèmes embarqués.
  - **Contreparties (en lien avec le cours)** : leur **phase n'est pas linéaire** (visible sur les tracés de phase, surtout près de la fréquence de coupure pour `ellip` et `cheby1`, induisant une distorsion de phase / un retard de groupe non constant) et leur **stabilité doit être vérifiée** (pôles strictement dans le cercle unité, sensibilité aux erreurs de quantification — d'où la décomposition en cascade de sections du second ordre `sos` dans `tsi.py`). On privilégie un RII lorsque la sélectivité et l'efficacité calculatoire priment, et un RIF lorsqu'une phase parfaitement linéaire et une stabilité garantie sont indispensables.

</div>
```
