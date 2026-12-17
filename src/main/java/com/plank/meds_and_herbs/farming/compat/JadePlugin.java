package com.plank.meds_and_herbs.farming.compat;

import java.util.Set;

import com.plank.meds_and_herbs.farming.MedsAndHerbsFarming;
import com.plank.meds_and_herbs.farming.block.HerbCropBlock;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.state.BlockState;
import snownee.jade.api.BlockAccessor;
import snownee.jade.api.IBlockComponentProvider;
import snownee.jade.api.ITooltip;
import snownee.jade.api.IWailaClientRegistration;
import snownee.jade.api.IWailaPlugin;
import snownee.jade.api.WailaPlugin;
import snownee.jade.api.config.IPluginConfig;

/**
 * Jade（玉）联动。
 *
 * <p>为什么需要它：作物长到最高一级后会被替换成本体的<b>成品植物方块</b>
 * （芦荟→aloe、草木樨→sweet_clover …），而那些方块是 {@code FlowerBlock}/{@code TallGrassBlock}，
 * <b>不是 {@link CropBlock}</b>，所以 Jade 自带的 {@code CropProgressProvider} 就不显示了。
 * 用户希望「所有作物都有生长状态」，于是这里补一个 provider：
 *
 * <ul>
 *   <li>本模组的 {@code *_crop}：Jade 原生就显示进度条，这里不重复插手；</li>
 *   <li>本体的 8 种成品植物方块：补一条「生长状态：成熟」，
 *       因为它们只会在完全成熟后才出现，本身就是成熟形态。</li>
 * </ul>
 *
 * <p>文案直接复用 Jade 自己的语言键 {@code tooltip.jade.crop_growth} /
 * {@code tooltip.jade.crop_mature}，这样中文自动就是「生长状态：成熟」，
 * 和原版作物完全一致，不用自己写翻译。
 */
@WailaPlugin
public class JadePlugin implements IWailaPlugin {

    public static final ResourceLocation MATURE =
            ResourceLocation.fromNamespaceAndPath(MedsAndHerbsFarming.MODID, "mature_plant");

    /** 本体的成品植物方块（这些小写 id 对应 8 种草药 + 车前草）。 */
    private static final Set<String> MATURE_PLANTS = Set.of(
            "meds_and_herbs:aloe",
            "meds_and_herbs:vinca",
            "meds_and_herbs:belladonna",
            "meds_and_herbs:chamomile",
            "meds_and_herbs:artemisia",
            "meds_and_herbs:opium",
            "meds_and_herbs:cotton",
            "meds_and_herbs:sweet_clover",
            "meds_and_herbs:plantago"
    );

    @Override
    public void registerClient(IWailaClientRegistration registration) {
        // 本体的成品植物都是 FlowerBlock 或 TallGrassBlock（草木樨是 TallFlowerBlock，
        // 它继承 DoublePlantBlock → BushBlock，不在 FlowerBlock 里），
        // 所以挂到这几个基类上比挂 Block.class 更精准，减少无谓回调。
        MatureProvider provider = new MatureProvider();
        registration.registerBlockComponent(provider, net.minecraft.world.level.block.FlowerBlock.class);
        registration.registerBlockComponent(provider, net.minecraft.world.level.block.TallGrassBlock.class);
        registration.registerBlockComponent(provider, net.minecraft.world.level.block.DoublePlantBlock.class);
    }

    /** 给本体成品植物补「生长状态：成熟」。 */
    public static class MatureProvider implements IBlockComponentProvider {

        @Override
        public ResourceLocation getUid() {
            return MATURE;
        }

        @Override
        public void appendTooltip(ITooltip tooltip, BlockAccessor accessor, IPluginConfig config) {
            BlockState state = accessor.getBlockState();
            Block block = state.getBlock();

            // 本模组作物交给 Jade 自带的进度条，这里别重复加
            if (block instanceof CropBlock || block instanceof HerbCropBlock) {
                return;
            }

            ResourceLocation id = BuiltInRegistries.BLOCK.getKey(block);
            if (!MATURE_PLANTS.contains(id.toString())) {
                return;
            }

            // 和原版小麦成熟时完全一致：
            // 原版 CropProgressProvider 到 100% 时走的是
            //   IThemeHelper.get().success(Component.translatable("tooltip.jade.crop_mature"))
            // 再用 tooltip.jade.crop_growth 包一层。success() 负责上那个绿色，
            // 直接塞裸 Component 会变成默认白色。
            tooltip.add(Component.translatable("tooltip.jade.crop_growth",
                    snownee.jade.api.theme.IThemeHelper.get()
                            .success(Component.translatable("tooltip.jade.crop_mature"))));
        }
    }
}
