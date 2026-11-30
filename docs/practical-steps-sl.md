# Izvedba projekta in preizkusov

Ukaze izvajamo v Bashu v korenu **GitOps repozitorija**, razen kjer je izrecno navedena druga mapa. Strežnik pripravimo po `ubuntu-server-setup-sl.md`. V terminalu aktiviramo `.venv` in izvedemo `source scripts/lib.sh`. Namestitev in poskuse izvajamo po vrsti; rezultatov v predlogi ne označimo kot uspešne vnaprej.

## 1 Priprava GitOps repozitorija

Na GitHubu ustvarimo svoj prazen **javni** repozitorij `online-boutique-gitops`, brez začetnega README. Ta postopek uporablja vejo `main`. V `.env` vpišemo njegov HTTPS URL, na primer `https://github.com/mojeime/online-boutique-gitops.git`. Začetni prikaz uporablja javni Git in javne slike, zato Argo CD ne potrebuje skrivnosti za branje repozitorija.

```bash
bash scripts/03-update-repo-url.sh
bash scripts/18-validate.sh
# Samo če mapa še ni repozitorij:
git init -b main
git status --short
```

V obstoječem repozitoriju izpustimo `git init`. Preverimo `git branch --show-current` in `git remote -v`. Če je začetna veja drugače poimenovana, jo v tem namenskem projektu preimenujemo z `git branch -M main`.

```bash
git add .env.example .gitignore .github README.md UPSTREAM.md \
  LICENSE.upstream versions.env requirements-dev.txt \
  argocd charts docs examples kind scripts evidence/.gitkeep
git commit -m 'Prepare Online Boutique GitOps laboratory'
# Dodamo samo, če origin še ne obstaja; zamenjamo svoje ime:
git remote add origin https://github.com/mojeime/online-boutique-gitops.git
git push -u origin main
```

Pri avtentikaciji za Git uporabimo svojo običajno GitHub prijavo ali upravljalnik poverilnic; žetona ne vstavljamo v URL. Na GitHubu preverimo, da obstajajo chart, `values-kind.yaml`, oba manifesta Argo CD in zelena validacija. `.env` ne sme biti objavljena.

## 2 Postavitev gruče in Argo CD

```bash
bash scripts/01-create-kind-cluster.sh
bash scripts/02-install-argocd.sh
source scripts/lib.sh
k get nodes -o wide
k get pods -n argocd
```

Skripta 01 ustvari namenski kubeconfig v `.tools/kubeconfig`, uporabi določen digest vozlišč in počaka na `Ready`. Ob ponovnem zagonu obstoječo istoimensko gručo uporabi; različice že ustvarjene gruče ne nadgradi. Skripta 02 prenese fiksirano izdajo Argo CD, uporablja server-side apply in počaka tudi na application-controller. Shranimo sliki S02 in S03.

## 3 Prva uvedba T01

```bash
bash scripts/04-apply-argocd-app.sh
bash scripts/13-wait-revision.sh "$(git rev-parse HEAD)"
bash scripts/14-capture-evidence.sh T01-zacetno
```

Bootstrap lokalno ustvari namespace, AppProject in Application. Argo CD nato prebere chart iz Git; `helm install` ali `kubectl apply` za aplikacijske Deployment objekte ne izvajamo. Projekt `diploma` dovoljuje samo naš repo, namespace `online-boutique` ter vrste Service, ServiceAccount in Deployment. Spremembe bootstrap manifestov pozneje zahtevajo ponovno skripto 04; aplikacija jih sama ne upravlja, ker spremlja samo pot charta.

Osnovni izris vsebuje 33 virov in 11 Deployment objektov: deset aplikacijskih storitev ter Redis. Loadgenerator je izključen. Stanje `Running` samo po sebi ni dovolj: preverimo `Ready`, `Synced`, `Healthy`, celotno revizijo GitOps in funkcionalnost. Skripta 13 ima omejeno čakanje in shrani časovno zaporedje v `evidence/`. Ne sproži ročne sinhronizacije.

## 4 Dostop in funkcionalni preizkus

Vzpostavimo port-forward in po potrebi SSH tunel po navodilih Ubuntu. Prijavno geslo prikažemo ločeno:

```bash
bash scripts/16-show-admin-password.sh
bash scripts/15-smoke-test.sh
```

HTTP skripta preveri začetno stran in `/_healthz`. V brskalniku odpremo izdelek, izberemo količino 2 in ga dodamo v košarico. Preverimo ime izdelka, količino in prikaz zneska ter izvedemo **simuliran** nakup s testnimi podatki. V rezultatih zapišemo korake in opažen izid. Ponudnik demo aplikacije plačilo, pošiljanje in e-pošto simulira; ne uporabljamo osebnih ali resničnih plačilnih podatkov. Zajamemo S04 in S05.

## 5 Sprememba konfiguracije T02

Pred vsakim poskusom preverimo čist delovni imenik z `git status --short` in prenesemo zadnje spremembe z `git pull --ff-only`. Počakamo, da je trenutno stanje zdravo.

```bash
bash scripts/08-demo-scale-via-git.sh 2
git diff -- charts/onlineboutique/values-kind.yaml
bash scripts/18-validate.sh
git add charts/onlineboutique/values-kind.yaml
git commit -m 'T02 Set frontend replicas to two'
date -u +%FT%TZ
git push
bash scripts/13-wait-revision.sh "$(git rev-parse HEAD)"
bash scripts/14-capture-evidence.sh T02-dve-repliki
```

Pričakujemo dve pripravljeni repliki frontenda in isto aplikacijsko sliko. Ne izvajamo `kubectl scale`. Posnetek S06 naj pokaže diff in končno stanje. Če želimo meriti čas od objave, posebej zabeležimo konec `git push`; čas v `result.json` pomeni čas **od zagona opazovalne skripte**, ne celotnega CI/CD toka.

## 6 Neposredni poseg in selfHeal T03

```bash
bash scripts/09-demo-self-heal.sh
bash scripts/14-capture-evidence.sh T03-po-popravku
```

Skripta zahteva zdrav trenutni HEAD, prebere število replik in ga poveča za ena. Shrani odgovor API na spremembo, nato opazuje povratek. Pri dveh želenih replikah poseže na tri in čaka na dve; Git commit se ne sme spremeniti. Za uspeh primerjamo začetno revizijo, sprejet poseg in končno vrednost. S07 naj poveže te tri dokaze. Kratkega `OutOfSync` ni nujno mogoče ujeti na sliki; zaradi tega poskusa ne ponavljamo samo za lepši zaslonski posnetek.

Brisanje poda ni enakovreden poskus: nov pod lahko ustvari Kubernetes Deployment controller brez Argo CD. Če se pojavi HPA, ga najprej izločimo iz tega laboratorijskega poskusa; pripravljeni chart ga ne vključuje.

## 7 Prune T04

Najprej komponento ustvarimo in potrdimo njeno pripravljenost:

```bash
bash scripts/10-demo-prune-loadgenerator.sh true
git add charts/onlineboutique/values-kind.yaml
git commit -m 'T04 Enable loadgenerator'
git push
bash scripts/13-wait-revision.sh "$(git rev-parse HEAD)"
k rollout status deployment/loadgenerator -n online-boutique --timeout=300s
bash scripts/14-capture-evidence.sh T04-pred-odstranitvijo
```

Nato odstranitev opišemo v Git:

```bash
bash scripts/10-demo-prune-loadgenerator.sh false
git add charts/onlineboutique/values-kind.yaml
git commit -m 'T04 Remove loadgenerator'
git push
bash scripts/13-wait-revision.sh "$(git rev-parse HEAD)"
k wait --for=delete deployment/loadgenerator -n online-boutique --timeout=180s
k get deployment,serviceaccount -n online-boutique
bash scripts/14-capture-evidence.sh T04-po-odstranitvi
```

Preverimo odsotnost Deployment in ServiceAccount `loadgenerator`; ta komponenta nima svojega Service. S08 pokaže obstoj prej in odsotnost po sinhronizaciji. Ne brišemo virov ročno, saj bi s tem izničili dokaz delovanja prune.

## 8 Priprava aplikacijskega repozitorija

Na GitHubu ustvarimo še prazen javni repozitorij `online-boutique-app`. V GitOps mapi izvedemo:

```bash
bash scripts/19-prepare-app-repo.sh ../online-boutique-app
cd ../online-boutique-app
git status --short
git add .github
git commit -m 'Configure frontend CI for diploma project'
git remote add origin https://github.com/mojeime/online-boutique-app.git
git push -u origin main
```

Skripta pridobi izvorno kodo v0.10.5, ustvari vejo main na določenem commitu in premakne izvorne workflowe v neaktivno mapo `.github/upstream-workflows-disabled`. Aktivna je samo pripravljena veriga za frontend. `upstream` ostane povezava do izvornega projekta. Skripta ne prepiše obstoječe ciljne mape in sama ne objavi kode.

V nastavitvah **aplikacijskega** repozitorija pod Settings → Secrets and variables → Actions nastavimo:

| Vrsta | Ime | Vrednost |
|---|---|---|
| Repository variable | `GITOPS_REPOSITORY` | `mojeime/online-boutique-gitops` |
| Repository secret | `GITOPS_DEPLOY_KEY` | Zasebni ključ SSH. Javni del je v nastavitvah GitOps repozitorija dodan kot deploy key s pravico pisanja. |

Ključ uporabimo izključno za dostavo iz aplikacijskega delovnega toka v konfiguracijski repozitorij. Morebitna pravila organizacije zahtevajo tudi njeno odobritev. Token v tem postopku spreminja samo values datoteko; ne potrebuje Kubernetes poverilnic. GitOps veja mora dovoljevati temu računu običajen push. Če zahteva pull request, workflow pravilno odpove pri push; uporabimo odobren PR postopek ali namenski laboratorijski repo z ustreznimi pravili. Zaščit obstoječih projektov ne izključujemo.

## 9 Prva slika in GHCR

V Actions aplikacijskega repozitorija ročno zaženemo `Test build and deliver frontend` na `main`, z `update_gitops = false`. Ta zagon izvede `go test ./...`, zgradi sliko za linux/amd64 in linux/arm64 ter jo objavi. GitOps še ne posodobi. Testni datoteki izbrane izvorne različice sta v paketih `money` in `validator`; ta korak ne preveri delovanja vseh mikrostoritev ali nakupa skozi uporabniški vmesnik. Če v podedovanem repozitoriju Actions niso omogočeni, jih vključimo za ta namenski repo.

V GitHub Packages odpremo `online-boutique-frontend` in nastavimo **Public**. Tudi javni Git repo lahko ustvari zaseben paket, zato tega ne preskočimo. Na strežniku preverimo **anonimen** prevzem z začasno prazno Docker konfiguracijo:

```bash
probe_dir="$(mktemp -d)"
# Zamenjamo račun in dejanski SHA uspešne gradnje:
DOCKER_CONFIG="$probe_dir" docker pull ghcr.io/mojeime/online-boutique-frontend:CELOTEN_APP_SHA
```

Mapa vsebuje samo začasno prazno konfiguracijo; po preverjanju jo lahko odstranimo. Če dobimo `unauthorized` ali `denied`, preverimo vidnost paketa. Osnovni projekt ne uporablja imagePullSecret. Shranimo S09 in S10 brez prikaza vrednosti skrivnosti.

## 10 Sprememba kode in dostava T05

V aplikacijskem repozitoriju odpremo `src/frontend/templates/home.html` ter pred izdelki dodamo viden napis, na primer `<p>Prikaz dostave z Argo CD</p>`. Ohranimo strukturo predloge. Pregledamo diff in objavimo samo spremembo te datoteke:

```bash
git add src/frontend/templates/home.html
git commit -m 'T05 Add diploma delivery message'
git push
```

CI mora uspešno zaključiti teste, gradnjo in objavo, nato pa v GitOps repozitorij zapisati **samo** `frontend.image.repository`, `frontend.image.tag` in `frontend.image.digest`. Pred commitom in push izvede še `18-validate.sh` nad spremenjeno konfiguracijo. Tag je SHA aplikacijske kode, digest pa nespremenljiv naslov objavljene slike. Globalni `images.tag` ostaja v0.10.5. Ob novi spremembi aplikacijske kode se proces sproži samodejno.

Argo CD ne čaka na ločen workflow `Validate GitOps configuration`, ki se izvaja po potisku. Zato konfiguracijo preverimo že pred objavo. To preverjanje vsebuje tudi pomožni ročni workflow v GitOps repozitoriju: njegov push z `GITHUB_TOKEN` ne sproži novega workflowa na dogodek push. [Pravila sprožanja GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow).

Ko je CI job `update` končan, se vrnemo v GitOps mapo:

```bash
cd ../online-boutique-gitops
git pull --ff-only
source scripts/lib.sh
bash scripts/13-wait-revision.sh "$(git rev-parse HEAD)"
bash scripts/14-capture-evidence.sh T05-nova-slika
```

Primerjamo prejšnje in nove slike vseh Deployment objektov; spremeniti se mora samo frontend. Osvežimo brskalnik in preverimo napis. Port-forward se ob zamenjavi poda lahko prekine; ponovno zaženemo skripto 07. S11 poveže aplikacijski commit, CI, GitOps commit, digest in prikaz trgovine.

Seznam za primerjavo se ob vsakem zajemu shrani v `deployment-images.tsv`. Za stanje pred spremembo uporabimo zajem po T04, za novo stanje pa zajem T05. Sklic `repository@digest` v Deployment objektu mora ustrezati zapisu iz Git. Pri večarhitekturni sliki ima indeks svoj digest, posamezne platforme pa svoje manifeste. Zato ne zahtevamo slepe enakosti indeksa in `imageID` iz poda. Povezavo preverimo s prikazom manifesta (zamenjamo račun in digest):

```bash
docker buildx imagetools inspect \
  ghcr.io/mojeime/online-boutique-frontend@sha256:DEJANSKI_DIGEST
```

Razlikovanje indeksa in platformnih manifestov opisuje [dokumentacija Docker](https://docs.docker.com/build/building/multi-platform/). Digest v Git določa uporabo že zgrajenega artefakta. Ponovne gradnje iste kode ne razglasimo za bitno ponovljivo, saj izvorni Dockerfile vsebuje tudi osnovno sliko brez fiksiranega digesta.

## 11 Neuspešna uvedba T06

Pred poskusom počakamo na zdravo stanje. Ne spreminjamo drugih nastavitev in v tem času ne prožimo CI. Namensko uporabimo oznako, ki ne obstaja, ter odstranimo prejšnji digest, sicer bi se še vedno uporabljala dobra slika:

```bash
bash scripts/17-set-frontend-image.sh \
  ghcr.io/mojeime/online-boutique-frontend does-not-exist-t06
git diff -- charts/onlineboutique/values-kind.yaml
git add charts/onlineboutique/values-kind.yaml
git commit -m 'T06 Demonstrate missing image'
bad_commit="$(git rev-parse HEAD)"
git push
```

Opazovalna skripta bo pri tem pričakovano končala brez uspeha:

```bash
if WAIT_TIMEOUT=300 bash scripts/13-wait-revision.sh "$bad_commit"; then
  echo 'Nepričakovan uspeh: preveri, ali uporabljena oznaka res ne obstaja.'
else
  echo 'Čakanje ni potrdilo zdrave uvedbe; vzrok je treba potrditi v dogodkih.'
fi
k get application online-boutique -n argocd \
  -o jsonpath='{.status.sync.revision}{"\n"}'
k get deployment frontend -n online-boutique \
  -o jsonpath='{.spec.template.spec.containers[*].image}{"\n"}'
k get pods -n online-boutique
k describe deployment frontend -n online-boutique
k get events -n online-boutique --sort-by=.metadata.creationTimestamp
bash scripts/14-capture-evidence.sh T06-napaka
```

Timeout sam ni dokaz vzroka. Najprej zahtevamo, da izpisana revizija ustreza `bad_commit` in Deployment že vsebuje `does-not-exist-t06`. Če je revizija še stara ali slika še dobra, napake slike še nismo preizkusili; preverimo dostop do Git in počakamo na dejansko uveljavitev. Periodično preverjanje repozitorija lahko traja dlje od kratkega časovnega okna. Nato v dogodkih poiščemo napako prevzema te slike in pri novih podih `ErrImagePull` oziroma `ImagePullBackOff`. Aplikacija je lahko `Synced`, vendar brez dokončanega rollouta. `Healthy` lahko prehodno ostane star ali se spremeni v `Progressing`; pozneje se lahko pojavi `Degraded`. Ne zahtevamo točno določenega časovnega zaporedja. Stari podi lahko ostanejo pripravljeni, zato spletna trgovina ni nujno povsem nedostopna. Shranimo S12. Na T07 preidemo, ko je slab sklic dejansko uveljavljen in je vzrok zabeležen; sicer T06 označimo kot nedokončan in opišemo težavo.

## 12 Povratek T07

Razveljavimo točno commit neuspešne uvedbe. Če smo odprli nov terminal, `bad_commit` ponovno nastavimo iz `git log --oneline`; ne uporabimo naključnega commita.

```bash
git status --short
git pull --ff-only
git revert --no-edit "$bad_commit"
git push
bash scripts/13-wait-revision.sh "$(git rev-parse HEAD)"
bash scripts/14-capture-evidence.sh T07-povratek
bash scripts/15-smoke-test.sh
```

Preverimo povrnjen digest, zdravo stanje in funkcionalnost. Po potrebi obnovimo port-forward. Git zgodovina mora vsebovati napačno spremembo in njen revert, kar pokažemo na S13. Če nastane konflikt, ga rešimo s pregledom values datoteke; ne uporabljamo `git reset --hard` ali force push. Argo CD ne izvede samodejnega poslovnega rollbacka zato, ker je nova slika slaba. Povratek konfiguracije ne obnovi Redis podatkov.

## 13 Dokazi in razlaga rezultatov

Predlogo `docs/results-template.csv` kopiramo v zasebno mapo `evidence/rezultati.csv`. Za T01–T07 vpišemo dejansko stanje, čas, commite, digest, izid ter pot do dokazov. Za ponovljene meritve dodamo nove vrstice. Načrt slik je v `docs/slike.md`.

Skripta 14 ne zbira Secret objektov ali kubeconfiga. Shrani tudi seznam deklariranih slik vseh Deployment objektov in pregled ServiceAccount objektov za dokaz T04. `metadata.json` vsebuje začetek in konec zajema ter oznako `COMPLETE` ali `PARTIAL`. Če kateri izpis odpove, se skripta konča z napako in ohrani že pridobljene dokaze. Zajem ponovimo oziroma dopolnimo; `COMPLETE` pomeni popoln zajem izpisov, ne uspeha preizkusa. Izpise vseeno pregledamo pred vključitvijo v diplomo. Slike so dopolnilo k izpisom, ne nadomestilo zanje. Ob kratkih prehodih uporabimo zaporedje CSV. Če podamo čase, jasno razlikujemo čas od push, čas CI in čas od zagona opazovanja do pripravljenosti. To niso produkcijske metrike DORA.

## 14 Pogoste težave

| Težava | Kaj preverimo |
|---|---|
| `Repository not found` | Objavljen repo, javna vidnost, pravilna veja in oba repo URL v Argo manifestih. |
| `Pending` | `k describe pod IME -n online-boutique`; prosti CPU/RAM in Ready vozlišča. |
| `ImagePullBackOff` | Natančna slika, obstoječ tag/digest, javni GHCR, omrežje in arhitektura. |
| `ComparisonError` ali `InvalidSpecError` | Pot charta, YAML ter dovoljene vrste virov v AppProject. |
| CI push zavrnjen | Prisotnost skrivnosti GITOPS_DEPLOY_KEY in dovoljenje za zapis namenskega ključa, spremenljivka GITOPS_REPOSITORY, pravila main. |
| `git push` non-fast-forward | `git fetch` in pregled sprememb; uskladimo lokalno vejo brez force push. |
| Trgovina po rollout ne odgovarja | Ponovno zaženemo port-forward, nato preverimo aplikacijske dogodke. |
| selfHeal nima učinka | Zdrav trenutni HEAD, enabled/selfHeal in odsotnost drugega upravljalca replik. |

Po shranitvi dokazov lahko izbrišemo samo to testno gručo:

```bash
bash scripts/11-delete-kind-cluster.sh --confirm-delete
```

S tem izginejo tudi začasni podatki Redis. GitHub repozitoriji in paketi ostanejo. Brisanje gruče ni del samih dokaznih poskusov.
