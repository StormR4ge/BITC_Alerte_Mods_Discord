# Alerte Discord des mises a jour de mods (BanditsInTheCastle)

Toutes les 15 min, GitHub verifie sur Steam la date de mise a jour de chaque mod.
Si un mod a change, un message part dans ton salon Discord (titre, image, lien vers le changelog).
Le tout premier passage enregistre juste les dates, sans rien poster.

## Installation (10 minutes)
1. Cree un compte sur github.com, puis un depot **Public** (ex : `bitc-mods-bot`).
   Public = minutes gratuites illimitees. Rien de secret n'est dans les fichiers : le webhook va dans un "secret".
2. Dans le depot : **Add file > Upload files** et envoie `verif_mods.py`, `config.json`, `LISEZMOI.md`
   et le dossier `.github` (avec `workflows/mods.yml` dedans). Clique **Commit changes**.
   (Si le dossier `.github` ne passe pas en glisser-deposer : **Add file > Create new file**, nom
   `.github/workflows/mods.yml`, et colle le contenu du fichier.)
3. Remplis `config.json` (crayon pour l'editer sur GitHub) : les IDs des mods, et `mon_mod`.
4. **Settings > Secrets and variables > Actions > New repository secret**
   Nom : `DISCORD_WEBHOOK`, valeur : l'URL du webhook Discord.
5. Onglet **Actions** > "Verification des mods du Workshop" > **Run workflow** pour le 1er passage.
   Ensuite ca tourne seul.

## Trouver les IDs des mods
PowerShell sur ton PC (adapte le chemin) :

    Get-ChildItem 'D:\SteamLibrary\steamapps\common\DayZ\!Workshop\*\meta.cpp' | ForEach-Object { $m = Select-String -Path $_.FullName -Pattern 'publishedid\s*=\s*(\d+)'; if ($m) { '"' + $m.Matches[0].Groups[1].Value + '",   // ' + $_.Directory.Name } }

Copie les lignes dans "mods" (enleve les `// nom` et la virgule de la derniere ligne,
ou garde-les dans un bloc-notes a cote pour savoir qui est qui).
Avec une collection Steam : mets juste son ID dans "collection" et laisse "mods" vide.

## Reglages (config.json)
- `message` : texte sous chaque mod mis a jour.
- `mention` : ex `@here` pour pinguer a chaque mise a jour ("" = pas de ping).
- `mention_si_mon_mod` : ping special quand c'est ton mod.

## A savoir
- GitHub met en pause les taches planifiees d'un depot public sans activite pendant 60 jours :
  si ca arrive, un mail te previent, un clic sur "Enable workflow" relance.
- Pour tester : onglet Actions > Run workflow, et regarde le journal.
