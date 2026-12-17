package com.plank.meds_and_herbs.farming;

import java.util.LinkedHashMap;
import java.util.Map;

import com.plank.meds_and_herbs.farming.item.SeedItem;

import net.minecraft.world.item.Item;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * 种子物品。
 *
 * <p>id 与 meds_and_herbs 1.20.1 的种子保持同名同义（aloe_seeds / seedscotton 之类除外，
 * 这里统一成 xxx_seeds），但命名空间是本模组，避免和本体将来新增的物品撞车。
 */
public final class ModItems {

    public static final DeferredRegister.Items REGISTRY =
            DeferredRegister.createItems(MedsAndHerbsFarming.MODID);

    private static final Map<String, DeferredItem<SeedItem>> SEEDS = new LinkedHashMap<>();

    public static final DeferredItem<SeedItem> ALOE_SEEDS = register("aloe_crop", "aloe_seeds");
    public static final DeferredItem<SeedItem> VINCA_SEEDS = register("vinca_crop", "vinca_seeds");
    public static final DeferredItem<SeedItem> BELLADONNA_SEEDS = register("belladonna_crop", "belladonna_seeds");
    public static final DeferredItem<SeedItem> CHAMOMILE_SEEDS = register("chamomile_crop", "chamomile_seeds");
    public static final DeferredItem<SeedItem> ARTEMISIA_SEEDS = register("artemisia_crop", "artemisia_seeds");
    public static final DeferredItem<SeedItem> OPIUM_SEEDS = register("opium_crop", "opium_seeds");
    public static final DeferredItem<SeedItem> COTTON_SEEDS = register("cotton_crop", "cotton_seeds");
    public static final DeferredItem<SeedItem> SWEET_CLOVER_SEEDS = register("sweet_clover_crop", "sweet_clover_seeds");

    private ModItems() {
    }

    private static DeferredItem<SeedItem> register(String cropName, String itemName) {
        DeferredItem<SeedItem> holder = REGISTRY.register(itemName,
                () -> new SeedItem(() -> ModBlocks.getCrop(cropName), new Item.Properties()));
        SEEDS.put(cropName, holder);
        return holder;
    }

    /**
     * @param cropName 作物方块名（如 {@code aloe_crop}）
     * @return 对应种子；没登记时抛异常，说明种子表与作物表对不上。
     */
    public static DeferredItem<SeedItem> seedFor(String cropName) {
        DeferredItem<SeedItem> seed = SEEDS.get(cropName);
        if (seed == null) {
            throw new IllegalStateException("No seed registered for crop: " + cropName);
        }
        return seed;
    }

    public static Map<String, DeferredItem<SeedItem>> seeds() {
        return SEEDS;
    }
}
