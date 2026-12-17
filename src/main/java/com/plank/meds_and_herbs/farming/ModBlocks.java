package com.plank.meds_and_herbs.farming;

import java.util.LinkedHashMap;
import java.util.Map;

import com.plank.meds_and_herbs.farming.block.HerbCropBlock;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * 作物方块注册。
 *
 * <p>每种草药一个「分阶段作物」方块，成熟后由 {@link HerbCropBlock} 替换成
 * meds_and_herbs 本体里对应的成品植物方块。成品方块只按 id 懒查询，
 * 编译期不依赖本体的 Java 类。
 */
public final class ModBlocks {

    public static final DeferredRegister.Blocks REGISTRY =
            DeferredRegister.createBlocks(MedsAndHerbsFarming.MODID);

    private static final Map<String, DeferredBlock<HerbCropBlock>> CROPS = new LinkedHashMap<>();

    /** 芦荟：1.20.1 的 aloe_0..aloe_5，最后一级成熟成 aloe 植株。 */
    public static final DeferredBlock<HerbCropBlock> ALOE_CROP = register("aloe_crop", 5, "meds_and_herbs:aloe");
    /** 长春花：vinca_1..vinca_6。 */
    public static final DeferredBlock<HerbCropBlock> VINCA_CROP = register("vinca_crop", 5, "meds_and_herbs:vinca");
    /** 颠茄：belladonna_1..belladonna_7。 */
    public static final DeferredBlock<HerbCropBlock> BELLADONNA_CROP = register("belladonna_crop", 6, "meds_and_herbs:belladonna");
    /** 洋甘菊：1.20.1 里最高一级就是可收形态，这里对应 1.21.1 本体的 chamomile 方块。 */
    public static final DeferredBlock<HerbCropBlock> CHAMOMILE_CROP = register("chamomile_crop", 4, "meds_and_herbs:chamomile");
    /** 艾蒿：artemisia_1..artemisia_5。 */
    public static final DeferredBlock<HerbCropBlock> ARTEMISIA_CROP = register("artemisia_crop", 4, "meds_and_herbs:artemisia");
    /** 罂粟：opium_1..opium_4。 */
    public static final DeferredBlock<HerbCropBlock> OPIUM_CROP = register("opium_crop", 3, "meds_and_herbs:opium");
    /** 棉花：cotton_0..cotton_6。 */
    public static final DeferredBlock<HerbCropBlock> COTTON_CROP = register("cotton_crop", 6, "meds_and_herbs:cotton");
    /** 甜三叶：sweet_cloverstage_0..5（两格高）。 */
    public static final DeferredBlock<HerbCropBlock> SWEET_CLOVER_CROP = register("sweet_clover_crop", 5, "meds_and_herbs:sweet_clover");
    /**
     * 车前草：本体只有成品方块，这里给它做一套真正的生长阶段（4 级）。
     * 特殊之处：它<b>没有种子</b>，是用车前草叶直接种的，
     * 所以 seedItem 指向本体的 plantago_leaf（中键取方块也会给叶子，符合直觉）。
     */
    public static final DeferredBlock<HerbCropBlock> PLANTAGO_CROP = registerPlantago();

    private ModBlocks() {
    }

    private static DeferredBlock<HerbCropBlock> register(String name, int lastStage, String matureBlockId) {
        ResourceLocation matureId = matureBlockId == null ? null : ResourceLocation.parse(matureBlockId);
        DeferredBlock<HerbCropBlock> holder = REGISTRY.register(name, () -> new HerbCropBlock(
                lastStage,
                () -> ModItems.seedFor(name).get(),
                matureId == null ? null : () -> LazyBlocks.get(matureId),
                cropProperties()));
        CROPS.put(name, holder);
        return holder;
    }

    /** 车前草：用本体 plantago_leaf 当"种子"，成熟后变成本体 plantago 方块。 */
    private static DeferredBlock<HerbCropBlock> registerPlantago() {
        ResourceLocation matureId = ResourceLocation.parse("meds_and_herbs:plantago");
        ResourceLocation leafId = ResourceLocation.parse("meds_and_herbs:plantago_leaf");
        DeferredBlock<HerbCropBlock> holder = REGISTRY.register("plantago_crop",
                () -> new HerbCropBlock(
                        3,                                   // 4 个阶段：0..3
                        () -> net.minecraft.core.registries.BuiltInRegistries.ITEM.get(leafId),
                        () -> LazyBlocks.get(matureId),
                        cropProperties()));
        CROPS.put("plantago_crop", holder);
        return holder;
    }

    private static BlockBehaviour.Properties cropProperties() {
        return BlockBehaviour.Properties.of()
                .mapColor(MapColor.PLANT)
                .noCollission()
                .randomTicks()
                .instabreak()
                .sound(SoundType.GRASS)
                .pushReaction(PushReaction.DESTROY)
                .noOcclusion();
    }

    /**
     * @param cropName 作物方块名（如 {@code aloe_crop}）
     * @return 对应的作物方块；没登记时抛异常，说明登记表被写坏了。
     */
    public static Block getCrop(String cropName) {
        DeferredBlock<HerbCropBlock> crop = CROPS.get(cropName);
        if (crop == null) {
            throw new IllegalStateException("No crop block registered as: " + cropName);
        }
        return crop.get();
    }

    public static Map<String, DeferredBlock<HerbCropBlock>> crops() {
        return CROPS;
    }
}
