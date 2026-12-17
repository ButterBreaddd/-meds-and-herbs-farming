package com.plank.meds_and_herbs.farming;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;

/**
 * 入口。
 *
 * <p>把 meds_and_herbs 1.20.1（Forge）里的「种子 + 分阶段生长」补进 1.21.1（NeoForge）本体：
 * 本体 1.21.1 只留了成品植物方块，既没有种子也没有生长过程。
 */
@Mod(MedsAndHerbsFarming.MODID)
public class MedsAndHerbsFarming {

    public static final String MODID = "meds_and_herbs_farming";
    /** 本体 modid，用来判断本体装没装。 */
    public static final String PARENT_MODID = "meds_and_herbs";

    /**
     * 本体自己的创造栏 id（{@code meds_and_herbs:meds_and_herbs_tab}，显示名「医疗与草药」）。
     * 种子直接塞进这一栏，而不是去原版「原料」栏另起一堆。
     */
    private static final ResourceKey<CreativeModeTab> PARENT_TAB =
            ResourceKey.create(Registries.CREATIVE_MODE_TAB,
                    ResourceLocation.fromNamespaceAndPath(PARENT_MODID, "meds_and_herbs_tab"));

    public MedsAndHerbsFarming(IEventBus modBus) {
        ModBlocks.REGISTRY.register(modBus);
        ModItems.REGISTRY.register(modBus);
        modBus.addListener(this::buildCreativeTabs);

        // 节气模组联动（可选）：给草药配适宜季节。没装就自动跳过。
        com.plank.meds_and_herbs.farming.compat.EclipticSeasonsCompat.init();
    }

    private void buildCreativeTabs(BuildCreativeModeTabContentsEvent event) {
        if (!ModList.get().isLoaded(PARENT_MODID)) {
            return;
        }
        // 只往本体的「医疗与草药」栏里加，别处不动
        if (!PARENT_TAB.equals(event.getTabKey())) {
            return;
        }
        ModItems.seeds().values().forEach(seed -> event.accept(new ItemStack(seed.get())));
    }
}
