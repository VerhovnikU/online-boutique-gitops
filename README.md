# Praktični projekt Online Boutique z Argo CD

Projekt vsebuje Helm chart, konfiguracijo gruče kind, Argo CD Application in AppProject, skripte za izvedbo poskusov ter primer CI za frontend. Ciljno okolje je Ubuntu 24.04 LTS x86_64 z Dockerjem. Vse tri vozlišča kind tečejo na istem gostitelju.

Začni z [navodili za Ubuntu](docs/ubuntu-server-setup-sl.md), nato sledi [celotnemu postopku](docs/practical-steps-sl.md). [Načrt slik](docs/slike.md) povezuje posnetke s poglavjem diplome; [predloga rezultatov](docs/results-template.csv) čaka na dejanske meritve.

## Kaj je pripravljeno

- `versions.env`: izbrane različice orodij in digest slike vozlišč.
- `kind/`: lokalna gruča z enim nadzornim in dvema delovnima vozliščema.
- `charts/onlineboutique/`: izvorne predloge in lokalne prilagoditve; frontend ima svojo sliko, tag in digest.
- `argocd/`: omejen projekt `diploma` in aplikacija `online-boutique`.
- `scripts/`: namestitev, preverjanje, opazovanje in zajem dokazov.
- `.github/workflows/`: preverjanje konfiguracije ter neobvezna ročna sprememba slike.
- `examples/app-repo-workflows/`: CI, ki ga prenesemo v **aplikacijski** repozitorij.

## Kratek vrstni red

Po namestitvi Dockerja in Pythona ter prenosu te mape na strežnik:

```bash
cp .env.example .env
# V .env zamenjaj UPORABNIK s svojim GitHub računom.
bash scripts/install-tools.sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
bash scripts/00-check-tools.sh
bash scripts/03-update-repo-url.sh
bash scripts/18-validate.sh
```

Nato objavi GitOps repozitorij na GitHubu po podrobnih navodilih. Argo CD mora imeti dostop do dejansko objavljene veje `main`.

```bash
bash scripts/01-create-kind-cluster.sh
bash scripts/02-install-argocd.sh
bash scripts/04-apply-argocd-app.sh
bash scripts/13-wait-revision.sh "$(git rev-parse HEAD)"
```

Geslo izpiši ločeno s `bash scripts/16-show-admin-password.sh`. V dveh dodatnih terminalih zaženi skripti `06-port-forward-argocd.sh` in `07-port-forward-frontend.sh`. Za oddaljeni strežnik dodaj SSH tunel po navodilih.

## Izvedeni laboratorij

GitOps repozitorij je na [GitHubu](https://github.com/VerhovnikU/online-boutique-gitops), aplikacijski repozitorij pa je [online-boutique-app](https://github.com/VerhovnikU/online-boutique-app). Dejanska postavitev uporablja Ubuntu 24.04.5, Docker 29.1.3, Kubernetes v1.34.3 in Argo CD v3.4.15. Stanje datoteke values-kind.yaml po preizkusih vsebuje dve repliki in dostavljeno sliko frontenda. Za ponovitev T02 iz osnovnega stanja glej začetno revizijo 5db81805c9941d297847844208fde3f23b0c9b30.

Za ponovljiv nakup v testnem okolju pri delujočem posredovanju vrat izvedi `python3 scripts/20-checkout.py evidence/nov-nakup`. Izpis in potrditev simuliranega naročila se shranita v novo mapo. Lokalni vrati sta 8081 za trgovino in 8080 za Argo CD.

## Obseg preverjanja

`18-validate.sh` izvaja Helm lint, dejansko izriše manifeste več scenarijev in preveri, da sprememba slike frontenda ne spremeni drugih storitev. To še ne potrjuje delovanja v živi gruči, dostopnosti GHCR ali uspešnega izvajanja GitHub Actions. Te korake izvedemo na ciljnem strežniku in shranimo rezultate.

Skripte ne naredijo samodejnega `git push`. Izjema sta workflowa, ki ju uporabnik zavestno vključi na GitHubu. Objavo repozitorijev, nastavitev žetona in vidnost paketa opravimo po navodilih. Ne vključuj `.env`, `.tools`, `.venv` ali zbranih dokazov v javni repozitorij.

Izvor predlog in spremembe so opisani v [UPSTREAM.md](UPSTREAM.md). Projekt je laboratorijski prikaz dostave; Redis uporablja začasno shrambo in ni namenjen hranjenju resničnih naročil.
