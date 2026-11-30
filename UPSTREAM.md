# Izvor in lokalne prilagoditve

Helm predloge izvirajo iz [GoogleCloudPlatform microservices-demo v0.10.5](https://github.com/GoogleCloudPlatform/microservices-demo/tree/v0.10.5/helm-chart), commit `16a51f8dbabc4af2c4c82f81ca6d4813888c2c34`. Izvorno licenco Apache 2.0 vsebuje `LICENSE.upstream`. Avtorska obvestila so ohranjena.

Primerjava z arhivom tega commita je potrdila, da se prevzete datoteke charta razlikujejo samo v:

- `templates/frontend.yaml`: dodano število replik in neodvisen naslov slike z možnostjo digesta;
- `values.yaml`: dodane privzete vrednosti za ti razširitvi.

Datoteka `values-kind.yaml` je lokalna konfiguracija. Skripte, Argo CD manifesti, konfiguracija kind, navodila in workflowi so dodatki za diplomski laboratorij. Ne gre za nespremenjeno uradno distribucijo Googlovega projekta.

Aplikacijsko kodo pridobi `scripts/19-prepare-app-repo.sh` iz istega commita. Pri lastnih spremembah ohranimo izvorno licenco in zgodovino ter dokumentiramo, kaj smo spremenili.
