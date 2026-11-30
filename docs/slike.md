# Načrt slik za praktično poglavje

Posnetke dodamo po izvedbi. Imena ustrezajo mestom v diplomi. Pri sestavljenem dokazu lahko uporabimo dva jasno označena podposnetka.

## Slika 1 Arhitektura praktičnega okolja

Datoteka: `S01-arhitektura.png`

Tukaj dodamo shemo povezav med aplikacijskim repozitorijem, GitHub Actions, GHCR, GitOps repozitorijem in gručo. Osnova za shemo je docs/arhitektura.mmd. Vir: lastni prikaz zasnove.

## Slika 2 Vozlišča testne gruče

Datoteka: `S02-vozlisca.png`

Tukaj dodamo izpis k get nodes -o wide z vsemi tremi vozlišči, njihovimi vlogami, različico in stanjem Ready. Vir: lastni posnetek izvedbe.

## Slika 3 Pripravljene komponente Argo CD

Datoteka: `S03-argocd-komponente.png`

Tukaj dodamo izpis podov v namespace argocd. Posnetek ne sme vsebovati začetnega gesla ali vsebine skrivnosti. Vir: lastni posnetek izvedbe.

## Slika 4 Prva sinhronizacija Online Boutique

Datoteka: `S04-prva-sinhronizacija.png`

Tukaj dodamo pogled aplikacije v Argo CD z revizijo Git, stanjem sinhronizacije in stanjem virov. Vir: lastni posnetek izvedbe.

## Slika 5 Funkcionalni prikaz spletne trgovine

Datoteka: `S05-trgovina.png`

Tukaj dodamo začetno stran oziroma rezultat testnega nakupa. V opisu navedemo izvedene korake in uporabljene testne podatke brez osebnih podatkov. Vir: lastni posnetek izvedbe.

## Slika 6 Sprememba konfiguracije prek Git

Datoteka: `S06-sprememba-replik.png`

Tukaj dodamo diff vrednosti frontend.replicas in izpis dveh pripravljenih replik po sinhronizaciji. Vir: lastni posnetek izvedbe.

## Slika 7 Popravek neposrednega posega

Datoteka: `S07-self-heal.png`

Tukaj povežemo začetni dve repliki, odgovor API na spremembo na tri in končno vrnitev na dve pri istem Git commitu. Vir: lastni posnetek izvedbe.

## Slika 8 Odstranitev generatorja obremenitve

Datoteka: `S08-prune.png`

Tukaj dodamo primerjavo obstoječih virov pred izključitvijo in njihove odsotnosti po novi sinhronizaciji. Vir: lastni posnetek izvedbe.

## Slika 9 Testiranje in gradnja frontenda

Datoteka: `S09-ci.png`

Tukaj dodamo uspešno zaključene korake testiranja, gradnje in objave z vidnim aplikacijskim commitom. Vir: lastni posnetek izvedbe.

## Slika 10 Objavljena slika v GHCR

Datoteka: `S10-ghcr.png`

Tukaj dodamo paket, oznako slike in digest. V opisu zabeležimo tudi uspešen anonimen prevzem s strežnika. Vir: lastni posnetek izvedbe.

## Slika 11 Sledljivost dostavljene spremembe

Datoteka: `S11-dostavljena-sprememba.png`

Tukaj dodamo spremembo frontend.image v GitOps, novo revizijo v Argo CD in vidni napis v trgovini. V opisu povežemo oba commita in digest. Vir: lastni posnetek izvedbe.

## Slika 12 Neuspešen prevzem slike

Datoteka: `S12-neuspesna-uvedba.png`

Tukaj dodamo napačno sliko v specifikaciji, dogodke napake in stanje podov. V opisu ločimo sinhronizacijo od pripravljenosti nove različice. Vir: lastni posnetek izvedbe.

## Slika 13 Povratek prek Git zgodovine

Datoteka: `S13-povratek.png`

Tukaj dodamo commit napačne uvedbe, njegov revert ter zdravo stanje obnovljene konfiguracije. Vir: lastni posnetek izvedbe.

