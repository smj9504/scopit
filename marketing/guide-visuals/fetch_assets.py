"""Download the CC0 assets the guide scenes use, into a cache folder outside git.

    python -I fetch_assets.py <cache-dir>

Everything comes from Poly Haven (polyhaven.com/license) and ambientCG
(docs.ambientcg.com/license), both CC0: free for commercial use, no
attribution needed. Files already in the cache are skipped.
"""
import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

UA = {"User-Agent": "guide-visuals"}

MODELS = """
sofa_02 sofa_03 ArmChair_01 modern_arm_chair_01 modern_coffee_table_01 CoffeeTable_01 coffee_table_round_01
Television_01 television_02 modern_wooden_cabinet wooden_bookshelf_worn wooden_display_shelves_01 Shelf_01
decorative_book_set_01 book_encyclopedia_set_01 potted_plant_01 potted_plant_02 potted_plant_04
desk_lamp_arm_01 fancy_picture_frame_01 fancy_picture_frame_02 hanging_picture_frame_01 hanging_picture_frame_02
hanging_picture_frame_03 ceramic_vase_01 ceramic_vase_02 ceramic_vase_03 ceramic_vase_04 brass_vase_01
antique_ceramic_vase_01 tea_set_01 wooden_bowl_01 side_table_01 side_table_tall_01 ClassicNightstand_01
dining_table dining_chair_02 WoodenChair_01 painted_wooden_chair_01 Rockingchair_01 vintage_grandfather_clock_01
Ukulele_01 hand_truck clipboard measuring_tape_01 cardboard_box_01 trashbag throw_pillows_01 mantel_clock_01
all_purpose_cleaner bleach_bottle drain_cleaner multi_cleaner_bottle pipe_wrench crowbar_01 metal_toolbox
wooden_ladder ladder_sectioned_01 ceiling_fan modern_ceiling_lamp_01 steel_frame_shelves_01 wicker_basket_01
old_bed_frame vintage_suitcase mid_century_lounge_chair round_wooden_table_01 wooden_stool_01 dartboard
classic_laptop gaming_console boombox vintage_telephone_wall_clock rubber_duck_toy marble_bust_01
wooden_cutting_board food_lime_01 plastic_bottle_gallon Drill_01 cement_bag trowel_01
flathead_screwdriver cross_pein_hammer handsaw_wood drawer_cabinet vintage_cabinet_01
ornate_mirror_01 standing_picture_frame_01 tool_cart utility_box_01 WetFloorSign_01 binder_notebook
""".split()

TEXTURES = """
plywood oriented_strand_board white_oak_veneer oak_veneer_01 oak_wood_planks laminate_floor_02 laminate_floor_03
wood_floor wood_floor_worn plank_flooring_02 plank_flooring_04 plastered_wall plastered_wall_04 marble_01
granite_tile_02 terrazzo_tiles concrete_floor_worn_001 smooth_concrete_floor fine_grained_wood raw_plank_wall
kitchen_wood dark_wood american_walnut_veneer white_maple_veneer terry_cloth rough_linen polystyrene
smoke_speckled_veneer damaged_plaster worn_plaster_wall dirty_carpet long_white_tiles coated_pine
concrete_wall_006 clean_asphalt garage_floor wool_boucle poly_wool_herringbone
""".split()

HDRIS = "studio_small_09 white_home_studio small_empty_room_1 photo_studio_loft_hall burnt_warehouse kiara_interior".split()

AMBIENTCG = "Granite002A Granite005A Marble012 Cardboard004 Carpet012 Leaking003 Leaking007 Foam003 Wood049 Wood066".split()


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
        return r.read()


def save(path, url):
    if path.exists() and path.stat().st_size:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(get(url))


def safe(base, rel):
    p = (base / rel).resolve()
    if base.resolve() not in p.parents:
        raise ValueError(f"path escapes cache: {rel}")
    return p


def main(cache):
    missing = []

    def attempt(label, fn):
        try:
            fn()
        except Exception as e:  # keep going: a scene that needs it fails by name later
            missing.append(f"{label}: {e}")

    def model(name):
        base = cache / "models" / name
        if (base / "ok").exists():
            return
        f = json.loads(get(f"https://api.polyhaven.com/files/{name}"))["blend"]
        b = f["1k"]["blend"]
        save(base / f"{name}.blend", b["url"])
        for rel, inc in b.get("include", {}).items():
            save(safe(base, rel), inc["url"])
        (base / "ok").write_text("")

    def texture(name):
        base = cache / "textures" / name
        f = json.loads(get(f"https://api.polyhaven.com/files/{name}"))
        for key, out in (("Diffuse", "diff"), ("Rough", "rough"), ("Displacement", "disp")):
            if key in f:
                save(base / f"{out}.jpg", f[key]["2k"]["jpg"]["url"])

    def hdri(name):
        f = json.loads(get(f"https://api.polyhaven.com/files/{name}"))
        save(cache / "hdris" / f"{name}.hdr", f["hdri"]["2k"]["hdr"]["url"])

    def acg(name):
        base = cache / "textures" / name
        if base.exists():
            return
        z = zipfile.ZipFile(io.BytesIO(get(f"https://ambientcg.com/get?file={name}_2K-JPG.zip")))
        base.mkdir(parents=True)
        for n in z.namelist():
            for tag, out in (("_Color", "diff"), ("_Roughness", "rough"), ("_Displacement", "disp"), ("_Opacity", "opacity")):
                if tag in n and n.lower().endswith(".jpg"):
                    (base / f"{out}.jpg").write_bytes(z.read(n))

    for kind, names in ((model, MODELS), (texture, TEXTURES), (hdri, HDRIS), (acg, AMBIENTCG)):
        for n in names:
            attempt(f"{kind.__name__} {n}", lambda: kind(n))
    print(f"cache ready in {cache}")
    for m in missing:
        print("missing:", m)


main(Path(sys.argv[1]))
