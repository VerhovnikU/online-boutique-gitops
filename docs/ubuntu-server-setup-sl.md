# Priprava Ubuntu strežnika

Predviden je Ubuntu 24.04 LTS na arhitekturi x86_64. Za ta laboratorij predvidimo 4 procesorska jedra, 12 GB RAM in 30 GB prostega prostora; 16 GB RAM omogoča več rezerve. To je izbrana začetna velikost okolja, ne izmerjena minimalna zahteva aplikacije. Delovni vozlišči kind si delita fizične vire gostitelja.

## Docker in osnovna orodja

Na svežem Ubuntu namestimo osnovna orodja:

```bash
sudo apt update
sudo apt install -y ca-certificates curl git python3 python3-venv
```

Docker Engine namestimo iz uradnega repozitorija po [navodilih Docker za Ubuntu](https://docs.docker.com/engine/install/ubuntu/). Če je Docker že nameščen, ga najprej preverimo in ne odstranjujemo obstoječe namestitve. Za novo namestitev uporabimo:

```bash
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
  -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
. /etc/os-release
printf 'deb [arch=%s signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu %s stable\n' \
  "$(dpkg --print-architecture)" "$VERSION_CODENAME" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io \
  docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"
```

Odjavimo se in ponovno prijavimo. Članstvo v skupini `docker` omogoča upravljanje Docker demona z obsežnimi pravicami na gostitelju; uporabimo namenski laboratorijski račun. Nato preverimo:

```bash
docker info
docker run --rm hello-world
uname -m
free -h
df -h .
```

Ne nastavljamo javno dostopnega Docker API. Za Git, prenose slik in namestitev potrebujemo dostop HTTPS navzven. Dostop SSH uredimo z obstoječimi pravili strežnika; ta projekt ne spreminja požarnega zidu.

## Projektna orodja

Mapo `online-boutique-gitops` prenesemo na strežnik brez `.git`, `.env`, `.tools` in `.venv`, če uporabimo ZIP. Če je naš GitOps repozitorij že objavljen, ga kloniramo. V korenu mape izvedemo:

```bash
cp .env.example .env
nano .env
bash scripts/install-tools.sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
bash scripts/00-check-tools.sh
```

Installer prenese različice iz `versions.env`, preveri SHA256 prenesenih orodij in jih shrani v `.tools/bin`. Ne spreminja sistemskih orodij. Če prenos ali preverjanje ne uspe, se ustavi. `requirements-dev.txt` potrebujemo za lokalno preverjanje YAML; namestitvene in opazovalne skripte uporabljajo standardno knjižnico Python.

V novem terminalu za ročne ukaze `k` uporabimo:

```bash
cd /pot/do/online-boutique-gitops
source .venv/bin/activate
source scripts/lib.sh
k get nodes
```

Funkcija `k` uporablja projektni kubeconfig in kontekst `kind-online-boutique-gitops`. Navaden `kubectl` brez tega konteksta lahko cilja drugo gručo. Projektni kubeconfig nastane šele po skripti `01-create-kind-cluster.sh`.

## Dostop iz osebnega računalnika

Na Ubuntu strežniku pustimo v ločenih terminalih odprti skripti:

```bash
bash scripts/06-port-forward-argocd.sh
bash scripts/07-port-forward-frontend.sh
```

Na osebnem računalniku odpremo tretji terminal:

```bash
ssh -N -L 8080:127.0.0.1:8080 -L 8081:127.0.0.1:8081 uporabnik@streznik
```

V lokalnem brskalniku odpremo [Argo CD](https://localhost:8080) in [trgovino](http://localhost:8081). Argo CD ima privzeto samopodpisano potrdilo; v laboratoriju preverimo, da smo povezani na svoj SSH tunel. Geslo iz skripte 16 uporabimo samo za prijavo in ga nato zamenjamo v uporabniškem vmesniku. Pri zajemu slik skrijemo gesla in žetone.

Če delamo neposredno na Ubuntu namizju, tunela ne potrebujemo. Na ARM ali Macu moramo posebej preveriti arhitekturno podporo vseh osnovnih slik Online Boutique; frontend CI pripravi amd64 in arm64, vendar s tem še ne preveri ostalih slik.

## Izbrane različice in ponovljivost

Osnova je kind v0.31.0 s sliko Kubernetes v1.34.3, Argo CD v3.3.13 in Helm v3.17.3. To so fiksirane različice za opisani primer, ne oznaka »latest«. Pred dejansko izvedbo preverimo obvestila o izdajah in po potrebi nadgradimo `versions.env`, nato ponovimo preverjanje in v rezultatih navedemo uporabljene različice.

- [Izdaja kind v0.31.0 in digesti vozlišč](https://github.com/kubernetes-sigs/kind/releases/tag/v0.31.0)
- [Izdaja Argo CD v3.3.13](https://github.com/argoproj/argo-cd/releases/tag/v3.3.13)
- [Namestitev Helm](https://helm.sh/docs/intro/install/)
