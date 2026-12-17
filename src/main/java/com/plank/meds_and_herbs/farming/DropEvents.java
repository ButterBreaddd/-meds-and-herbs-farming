package com.plank.meds_and_herbs.farming;

import java.util.List;
import java.util.Map;

import com.plank.meds_and_herbs.farming.block.HerbCropBlock;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DoublePlantBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.level.BlockDropsEvent;

/**
 * 破坏方块时补种子掉落。
 *
 * <p>数量按需求分开：
 * <ul>
 *   <li><b>野外植物</b> —— meds_and_herbs 本体那些成品植物方块（自然生成刷出来的就是它们），
 *       破坏后掉 <b>0~2</b> 个对应种子；</li>
 *   <li><b>成熟作物</b> —— 玩家种下的 {@code *_crop}，收到手后掉 <b>1~3</b> 个对应种子。</li>
 * </ul>
 *
 * <p><b>关键</b>：作物长到 {@code age == lastStage} 后，随机刻会把它<b>替换成本体的成品植物方块</b>
 * （1.20.1 原版就是这么设计的）。所以「收成熟的作物」实际上分两种情况：
 * <ol>
 *   <li>玩家在它还是 {@code *_crop} 且 age 到顶时挖掉 → 走作物分支；</li>
 *   <li>它已经自己转成了本体成品方块 → 走「本体方块」分支，但这时要能认出
 *       <b>这是自己种出来的，不是野生的</b>，否则就只给 0~2 而不是 1~3。</li>
 * </ol>
 * 第 2 种情况靠 {@link CropOriginTracker} 记录的位置判断。
 *
 * <p>种子是<b>额外</b>加的，不替换本体原来的战利品；只对玩家破坏生效。
 */
@EventBusSubscriber(modid = MedsAndHerbsFarming.MODID)
public final class DropEvents {

    /** 本体成品方块 id → 本模组种子 id。 */
    private static final Map<String, String> MATURE_TO_SEED = Map.of(
            "meds_and_herbs:aloe", "aloe_seeds",
            "meds_and_herbs:vinca", "vinca_seeds",
            "meds_and_herbs:belladonna", "belladonna_seeds",
            "meds_and_herbs:chamomile", "chamomile_seeds",
            "meds_and_herbs:artemisia", "artemisia_seeds",
            "meds_and_herbs:opium", "opium_seeds",
            "meds_and_herbs:cotton", "cotton_seeds",
            "meds_and_herbs:sweet_clover", "sweet_clover_seeds"
    );

    /** 野外植物：0~2 个。 */
    private static final int WILD_MIN = 0;
    private static final int WILD_MAX = 2;
    /** 成熟作物：1~3 个。 */
    private static final int MATURE_MIN = 1;
    private static final int MATURE_MAX = 3;

    private DropEvents() {
    }

    @SubscribeEvent
    public static void onBlockDrops(BlockDropsEvent event) {
        if (!(event.getLevel() instanceof ServerLevel level)) {
            return;
        }
        // 只处理玩家挖的，避免爆炸/活塞/自动农场刷种子
        Entity breaker = event.getBreaker();
        if (!(breaker instanceof Player)) {
            return;
        }

        BlockState state = event.getState();
        Block block = state.getBlock();
        RandomSource random = level.getRandom();
        List<ItemEntity> drops = event.getDrops();

        // --- 1) 还是作物方块形态 ---
        if (block instanceof HerbCropBlock crop) {
            int age = state.getValue(HerbCropBlock.AGE);
            if (age >= crop.getLastStage()) {
                // 成熟：战利品表原本给过 1 个保底种子，先清掉再按 1~3 重给，
                // 否则会变成 2~4，超出需求。
                drops.removeIf(e -> e.getItem().is(crop.getSeedItem()));
                addSeedDrop(level, event, drops, crop.getSeedItem(),
                        roll(random, MATURE_MIN, MATURE_MAX));
            }
            // 没成熟：保留战利品表那 1 个（相当于收回种子）
            return;
        }

        // --- 2) 本体成品植物 ---
        // 两格高的（草木樨）只认下半，否则挖上面那一半会白掉一份
        if (state.hasProperty(BlockStateProperties.DOUBLE_BLOCK_HALF)
                && state.getValue(BlockStateProperties.DOUBLE_BLOCK_HALF) != DoubleBlockHalf.LOWER) {
            return;
        }

        ResourceLocation blockId = BuiltInRegistries.BLOCK.getKey(block);
        String seedName = MATURE_TO_SEED.get(blockId.toString());
        if (seedName == null) {
            return;
        }
        Item seed = BuiltInRegistries.ITEM.get(
                ResourceLocation.fromNamespaceAndPath(MedsAndHerbsFarming.MODID, seedName));

        // 这个位置原来是玩家种的作物 → 算「种出来的」，给 1~3；否则算野生，给 0~2
        boolean planted = CropOriginTracker.isPlantedByPlayer(level, event.getPos());
        int count = planted
                ? roll(random, MATURE_MIN, MATURE_MAX)
                : roll(random, WILD_MIN, WILD_MAX);
        addSeedDrop(level, event, drops, seed, count);

        if (planted) {
            // 收掉了，别再记着
            CropOriginTracker.clear(level, event.getPos());
            if (block instanceof DoublePlantBlock) {
                CropOriginTracker.clear(level, event.getPos().above());
            }
        }
    }

    /** 闭区间 [min, max] 的随机数。 */
    private static int roll(RandomSource random, int min, int max) {
        if (max <= min) {
            return min;
        }
        return min + random.nextInt(max - min + 1);
    }

    private static void addSeedDrop(ServerLevel level, BlockDropsEvent event, List<ItemEntity> drops,
                                    Item item, int count) {
        if (item == null || item == net.minecraft.world.item.Items.AIR || count <= 0) {
            return;
        }
        var pos = event.getPos();
        drops.add(new ItemEntity(level,
                pos.getX() + 0.5D, pos.getY() + 0.5D, pos.getZ() + 0.5D,
                new ItemStack(item, count)));
    }
}
