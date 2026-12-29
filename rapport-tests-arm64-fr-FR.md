

## Audit élargi et correctifs de la branche de travail

Audit réalisé depuis le tag `android-v1.0.9-test` sur la branche `feat/french-piper-fr-fr`.

### Correctifs ajoutés dans ce lot

- Ajout de formulations françaises naturelles et polies dans le parseur local : alarmes, réveil, minuteurs, rappels relatifs, volume, multimédia, ouverture d’application et « Arrête le pilotage. »
- L’arrêt universel appelle directement `plugin:ultronpilot|halt` et renvoie une confirmation française, sans dépendre d’une IA.
- Francisation des confirmations et erreurs principales du plugin Android : alarmes, rappels, minuteurs, volume, multimédia, appels, lampe torche, batterie et réglages.
- Déclaration Android de `POST_NOTIFICATIONS` et `SCHEDULE_EXACT_ALARM`, en complément de `SET_ALARM`. La demande runtime et le comportement exact dépendent du fournisseur d’alarme et doivent être validés sur appareil.
- Traduction des titres et de l’aide principale de `PhoneSettings` en français de France.
- Ajout de tests Vitest couvrant 8 formulations vocales françaises et l’arrêt Pilot.

### Résultats réels après ces changements

```text
cd frontend && npm test -- --run
57 fichiers de test réussis
534 tests réussis
0 échec

cd frontend && npm test -- --run src/lib/commands.test.ts src/lib/routines.test.ts
2 fichiers de test réussis
89 tests réussis
0 échec

cd frontend && npm run build
Compilation TypeScript/Vite réussie
```

Le total frontend est passé de 526 à 534 tests avec les nouveaux cas français. Le build signale seulement les avertissements Vite déjà connus sur certains imports dynamiques.

### Vérification Kotlin/Android locale

La tentative locale `./gradlew :app:testDebugUnitTest --no-daemon` n’a pas pu configurer le projet car `android/src-tauri/gen/android/tauri.settings.gradle` n’est pas présent dans le checkout actuel. Le workflow CI régénère l’environnement Android via `tauri android build`; aucune réussite Kotlin locale supplémentaire n’est donc revendiquée ici. Aucun appareil Android physique, y compris Samsung Galaxy S24+, n’a été disponible ou testé.

### Limites fonctionnelles restantes à valider sur appareil

Les rappels actuels délèguent la programmation à l’application Horloge Android via les intents `ACTION_SET_ALARM` et `ACTION_SET_TIMER`. Cette intégration conserve la persistance et la reprise après redémarrage lorsque le fournisseur Android l’accepte, mais elle n’est pas un ordonnanceur de notifications propriétaire OpenUltron. Les permissions de notifications/alarmes exactes sont déclarées, mais la demande runtime, les changements de fuseau/heure d’été et l’affichage effectif doivent être vérifiés sur un téléphone réel.

La voix Piper reste côté backend avec cache local et n’est pas embarquée dans l’APK. En autonomie Android, la reconnaissance native `fr-FR` et le TTS natif français restent le fallback local. Le navigateur refuse toujours de sélectionner automatiquement une voix anglaise lorsqu’aucune voix française n’est disponible.

### Fichiers modifiés dans ce lot

- `android/src-tauri/gen/android/app/src/main/AndroidManifest.xml`
- `android/src-tauri/gen/android/app/src/main/java/com/ultron/phone/CommandPlugin.kt`
- `frontend/src/components/PhoneSettings.tsx`
- `frontend/src/lib/commands.ts`
- `frontend/src/lib/commands.test.ts`
- `rapport-tests-arm64-fr-FR.md`

Le build ARM64 déjà validé dans ce rapport correspond au commit `09bdfa0` et à l’APK dont le SHA-256 est indiqué plus haut. Une nouvelle compilation CI est nécessaire après ce lot pour produire l’APK correspondant aux permissions et commandes ajoutées.
