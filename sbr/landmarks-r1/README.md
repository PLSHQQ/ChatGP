# PLCraft SBR R1 — staged landmark templates

12 native vanilla Minecraft 1.21.11 structure templates (`DataVersion 4671`, datapack format 94.1). Original Minecraft-stylized landmarks inspired by SBR episodes and manga, not exact reproductions. Each template has a SHA-256 manifest; no entities, function triggers, world mutations on install, or automatic placement. Existing map stays unchanged. `build_landmarks.py` regenerates all assets; `render_landmarks.py` produces a block-isometric overview, not a Minecraft screenshot.

## Isolated QA
- Purpur 1.21.11-2568 loaded datapack `file/PLCraft_SBR_LANDMARKS_R1`.
- Vanilla `place template` loaded all 12 templates on the isolated overworld, at non-overlapping coordinates y=160.
- 12/12 native block checks passed, one representative expected material per template; do not treat as full collision/visual/gameplay QA.
- Unloaded all temporary QA chunk tickets and stopped staging server. No production changes.

## Next: map integration
Use a new staging world copied from the exact current Frontier. Locate every real stage offset and both routes from the plugin's own `routes.txt` and class metadata, not guessed coordinates. Place these templates away from checkpoint and horse lanes; preserve headroom, route exits, relic ownership, protected world borders and player data. Use the actual 1.21.11 client to inspect all angles. A route change, especially Arizona/Cañon City/Kansas, must be tested with both paths and existing SBR progression. Only then authorize a staged production deployment. Never paste these templates blindly in an existing production map.

Sources: https://jojo-portal.com/anime/sbr/story/ ; https://jojo-portal.com/about/sbr/ ; https://jojowiki.com/Steel_Ball_Run_(race) (chapter index, not primary source). No real story powers granted by these structures.
