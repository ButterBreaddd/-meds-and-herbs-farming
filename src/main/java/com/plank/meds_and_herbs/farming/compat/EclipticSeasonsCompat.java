package com.plank.meds_and_herbs.farming.compat;

import com.plank.meds_and_herbs.farming.MedsAndHerbsFarming;
import com.plank.meds_and_herbs.farming.ModBlocks;

import net.minecraft.world.level.block.Block;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.common.NeoForge;

/**
 * 节气模组（EclipticSeasons）联动：给草药配置「适宜生长的季节」。
 *
 * <p>季节按<b>真实植物习性</b>来配（下面每个都有依据）：
 *
 * <table border="1">
 *   <tr><th>草药</th><th>适宜季节</th><th>现实依据</th></tr>
 *   <tr><td>芦荟</td><td>春、夏</td><td>原产热带/亚热带，喜温暖怕寒，20~30℃ 最旺，冬季需室内</td></tr>
 *   <tr><td>长春花</td><td>春、夏、秋</td><td>热带出身但花期极长（「日日春」），温暖季都能长，霜后衰败</td></tr>
 *   <tr><td>颠茄</td><td>春、夏</td><td>欧洲林下草本，喜阴湿凉爽，花果期 6~8 月</td></tr>
 *   <tr><td>洋甘菊</td><td>春、秋</td><td>典型凉季作物，喜凉爽，高温会缩短花期，春秋最宜</td></tr>
 *   <tr><td>蒿</td><td>春、夏、秋</td><td>蒿属耐性强，春夏疯长，秋季开花，分布极广</td></tr>
 *   <tr><td>罂粟</td><td>春、夏</td><td>地中海型，早春发芽，初夏开花（一年生），怕湿热</td></tr>
 *   <tr><td>棉花</td><td>夏、秋</td><td>喜高温长日照，需积温高，夏季开花秋季吐絮</td></tr>
 *   <tr><td>草木樨</td><td>春、秋</td><td>耐寒耐旱的豆科牧草，春秋凉爽期生长最好</td></tr>
 *   <tr><td>车前草</td><td>春、秋</td><td>温带常见杂草，喜凉爽湿润，春秋最盛</td></tr>
 * </table>
 *
 * <p><b>关于 API 过时</b>：{@code RegisterAndModifyCropInfoEvent} 在新版被标了
 * {@code @Deprecated}（官方推荐改用数据包驱动的 {@code CropGrowControlBuilder}）。
 * 但读字节码确认过 <b>它仍然正常工作</b>：{@code CropInfoManager.init} 里还在调
 * {@code registerCropSeasonInfo}，事件注册的路径没被摘掉。用事件比写数据包简单得多，
 * 所以这里继续用它，只是抑制一下 deprecation 警告。
 *
 * <p><b>没装节气模组也不会崩</b>：{@link #init()} 先查 {@code ModList}；
 * 真正碰节气 API 的 {@link Listener} 是独立静态内部类，未加载时不会被解析。
 */
@SuppressWarnings("deprecation")
public final class EclipticSeasonsCompat {

    /** 节气模组的 modid。 */
    public static final String ES_MODID = "eclipticseasons";

    private EclipticSeasonsCompat() {
    }

    /** 在模组构造期调用；没装节气模组就直接跳过。 */
    public static void init() {
        if (!ModList.get().isLoaded(ES_MODID)) {
            return;
        }
        NeoForge.EVENT_BUS.register(Listener.class);
    }

    /**
     * 真正的监听器。<b>拆成独立的静态内部类</b>，让引用节气 API 的代码
     * 只在这个类被加载时才解析 —— 没装节气模组时 Listener 永远不会被类加载，
     * 也就不会因为找不到 {@code RegisterAndModifyCropInfoEvent} 而崩。
     */
    public static final class Listener {

        private Listener() {
        }

        @SubscribeEvent
        public static void onRegisterCropInfo(
                com.teamtea.eclipticseasons.api.event.RegisterAndModifyCropInfoEvent event) {
            register(event, "aloe_crop", "aloe",
                    com.teamtea.eclipticseasons.api.constant.crop.CropSeasonType.SP_SU);
            register(event, "vinca_crop", "vinca",
                    com.teamtea.eclipticseasons.api.constant.crop.CropSeasonType.SP_SU_AU);
            register(event, "belladonna_crop", "belladonna",
                    com.teamtea.eclipticseasons.api.constant.crop.CropSeasonType.SP_SU);
            register(event, "chamomile_crop", "chamomile",
                    com.teamtea.eclipticseasons.api.constant.crop.CropSeasonType.SP_AU);
            register(event, "artemisia_crop", "artemisia",
                    com.teamtea.eclipticseasons.api.constant.crop.CropSeasonType.SP_SU_AU);
            register(event, "opium_crop", "opium",
                    com.teamtea.eclipticseasons.api.constant.crop.CropSeasonType.SP_SU);
            register(event, "cotton_crop", "cotton",
                    com.teamtea.eclipticseasons.api.constant.crop.CropSeasonType.SU_AU);
            register(event, "sweet_clover_crop", "sweet_clover",
                    com.teamtea.eclipticseasons.api.constant.crop.CropSeasonType.SP_AU);
            register(event, "plantago_crop", "plantago",
                    com.teamtea.eclipticseasons.api.constant.crop.CropSeasonType.SP_AU);
        }

        /**
         * 同时给「本模组作物方块」和「本体成品方块」登记同一个季节，
         * 这样生长中与成熟后表现一致。
         *
         * @param cropName 本模组作物方块名（不含命名空间）
         * @param parentName 本体成品方块名（不含命名空间）
         */
        private static void register(
                com.teamtea.eclipticseasons.api.event.RegisterAndModifyCropInfoEvent event,
                String cropName, String parentName,
                com.teamtea.eclipticseasons.api.constant.crop.CropSeasonType type) {

            // 本模组的作物方块
            Block crop = ModBlocks.crops().get(cropName) == null
                    ? null : ModBlocks.crops().get(cropName).get();
            if (crop != null) {
                // 第三个参数 true = 允许覆盖已存在的配置
                event.registerCropSeasonInfo(crop, type, true);
            }

            // 本体的成品方块（芦荟/aloe 这种），按 id 懒查，编译期不依赖本体类
            Block parent = com.plank.meds_and_herbs.farming.LazyBlocks.get(
                    net.minecraft.resources.ResourceLocation.fromNamespaceAndPath(
                            MedsAndHerbsFarming.PARENT_MODID, parentName));
            if (parent != null) {
                event.registerCropSeasonInfo(parent, type, true);
            }
        }
    }
}
