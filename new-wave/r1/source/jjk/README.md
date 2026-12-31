# PLCraft EX visual migration R1 — JJK
Candidate scope: complete three existing partially integrated playable heroes (not new IDs).
- ex_hazenoki — Иори Хадзэноки, threshold 3550 development points (not consumed); R «Взрывной зуб» (22 energy, 3 hearts, range 8), G «Обратная техника» (24 energy, heal up to 3 hearts).
- ex_charles — Шарль Бернар, threshold 3650; R «Перо G: чернила» (18 energy; 2.5 hearts, range 6, 5-second mark), G «Следующая панель» (20 energy; one incoming marked hit over 2s).
- ex_kirara — Кирара Хоси, threshold 4000; R «Южный Крест» (20 energy, 6-second mark, range 8), G «Одинаковая звезда» (15 energy; consume mark, 2 seconds of slowness).

The original mechanics, ability costs, damage, existing permission/point checks, mode, spawn/claim/PvP guards, and original IDs are retained exactly. The five existing post-energy FX branches call the new FX and animation controllers; the shared Kirara branch covers R/G so six ability actions are hooked. If new FX OFF or budget rejects, old particles + sound still run. Animation gate OFF until the pack is active. No new public command. Existing /anime, /animeheroes -> additional catalog, /jjkextra, /jjkextra skills, /jjkextra items, keyboard and right-click entry routes preserved.

Main menu cards: slots 37,40,43. Additional-hero catalog cards: slots 18,19,21. Skill cards: slots 11,15. Existing profile text calls jexName; the profile is a written book, not a mini-icon interface. No duplicate collection database; existing active hero and development registry stay authoritative.

Production files in ready/ are replacements against exact downloaded preimages in source/. New tokens use exact anime:skill IDs. Legacy vanilla-model tokens still cast when their generated title/lore marker match; on the actual authorized cast, skills menu or item refresh they upgrade in place, preserving slot and quantity. Ordinary old-model items without marker do not migrate or vanish. The focused grant uses only empty player storage slots, never ground drops, and remains idempotent. Exact old/new focused ability tokens vanish on manual drop; canceled drops and ordinary items unaffected. Original non-focused grant behavior is unchanged. Existing tag guard now removes six exact newly minted custom skill model rods only when leaving the relevant hero. Older active tags/points/collections never changed by this patch.

## Verification
- 48/48 static exact comparisons.
- Native Purpur 1.21.11 + Skript 2.17.1: final 8 scripts parsed with zero errors; expected warning is a constant OFF animation gate.
- 57/57 native Skript checks of six legacy and six new item dispatch paths, exact costs, thresholds, lore, title/marker negatives.
- 51/51 actual CraftInventory GUI item/model checks, native inventory conversion/fill/idempotency/full storage tests, and Bukkit dropped-item events (synthetic Player proxy, actual entities). Earlier fixture attempted proxy UUID as real player; <none> proves unsuitable, replaced with true CraftInventory tests without altering live authorization wrappers. Actual player login/selection/cast/visual rendering still requires Minecraft client acceptance; no false claim of production gameplay.
- 9/9 exact candidate item definition→JSON model→PNG chains in assembled pack.
- Test sources: make_fixture.py, qa_java/JexNativeQA.java; result receipts only in qa_final_receipts.txt; no production player data.

## Deployment / rollback
Do not promote before the merged pack is available, exact alias chains verified, and owners authorize production scope. Install dependencies plcraft_new_fx.sk, plcraft_new_jjk_anim.sk first with default OFF, then expansion, tag guard and menu; use the existing single-script reload mechanism and verify each. Do not restart just for this patch. If pack URL/hash update requires restart, wait separate permission. The three original exact files are retained in source and hashes in patch_manifest.json. If rollback is needed after custom tokens were issued, reverting originals leaves collection/points untouched; /jjkextra items reissues old recognized controls, or preserve the compatibility patch and disable only new visual modules. Do not remove ordinary inventory items. Runtime test-only scripts/classes/jar must never be copied into production.
