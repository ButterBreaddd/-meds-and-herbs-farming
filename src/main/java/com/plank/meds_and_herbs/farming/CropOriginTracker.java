package com.plank.meds_and_herbs.farming;

import java.util.Collections;
import java.util.Map;
import java.util.WeakHashMap;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;

/**
 * 记录「哪些位置是玩家种下的作物」。
 *
 * <p>为什么需要它：本模组的作物长到顶后会自动<b>替换成本体的成品植物方块</b>
 * （芦荟→aloe、草木樨→sweet_clover …）。玩家来收的时候，看到的已经是本体方块了，
 * 光看方块类型没法区分「这是我自己种出来的」还是「野地里自然生成的」。
 * 而这两者需求给的种子数量不一样（1~3 vs 0~2），所以得记住来源。
 *
 * <p>实现上用 {@link WeakHashMap} 按维度存坐标集合，随世界卸载自然回收，
 * 不写盘、不影响存档结构。代价是<b>重启游戏后记录会丢</b>，
 * 重启前种下的那些成熟植物会被当成野生的（掉 0~2）。这是可以接受的取舍：
 * 宁可少给，也不给自动农场留刷物品的口子。
 */
public final class CropOriginTracker {

    private static final Map<Level, Map<BlockPos, Boolean>> PLANTED =
            Collections.synchronizedMap(new WeakHashMap<>());

    private CropOriginTracker() {
    }

    /** 记下某个位置是玩家种的。 */
    public static void markPlanted(ServerLevel level, BlockPos pos) {
        PLANTED.computeIfAbsent(level, k -> Collections.synchronizedMap(new java.util.HashMap<>()))
                .put(pos.immutable(), Boolean.TRUE);
    }

    public static boolean isPlantedByPlayer(Level level, BlockPos pos) {
        Map<BlockPos, Boolean> m = PLANTED.get(level);
        return m != null && m.containsKey(pos);
    }

    public static void clear(Level level, BlockPos pos) {
        Map<BlockPos, Boolean> m = PLANTED.get(level);
        if (m != null) {
            m.remove(pos);
        }
    }

    /** 断根/换方块等情况下顺手清掉，别让表无限长。 */
    public static void clearIfPresent(Level level, BlockPos pos) {
        clear(level, pos);
    }
}
