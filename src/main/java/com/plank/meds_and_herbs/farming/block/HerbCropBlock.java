package com.plank.meds_and_herbs.farming.block;

import java.util.function.Supplier;

import com.mojang.serialization.MapCodec;
import org.jetbrains.annotations.Nullable;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.DoublePlantBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;

/**
 * 草药作物 —— <b>直接继承原版 {@link CropBlock}</b>。
 *
 * <p>这样做的好处是不用自己造轮子，行为和小麦/胡萝卜完全一致：
 * <ul>
 *   <li>生长速度用原版的 {@code getGrowthSpeed}（看耕地湿润度、四周同类作物、光照）；
 *       单阶段大约 3~7 分钟，和原版作物手感一样；</li>
 *   <li>骨粉一次推进 2~5 级，和原版一致；</li>
 *   <li>光照不足 8 无法存活；</li>
 *   <li>只能种在耕地上（原版 CropBlock 就是这么判的）；</li>
 *   <li><b>Jade（玉）自动显示生长阶段</b> —— 它的 {@code CropProgressProvider}
 *       就是按 {@code instanceof CropBlock} + {@code getAge/getMaxAge} 工作的，
 *       继承原版就白嫖到了，不用写任何 Jade 代码。</li>
 * </ul>
 *
 * <p>唯一和原版不同的是：长到最高一级后会「结果」——替换成本体
 * meds_and_herbs 的成品植物方块（芦荟/长春花/…），这是 1.20.1 原设计。
 *
 * <p><b>注意</b>：{@link #AGE} 必须是 static，且枚举范围固定 0..7（原版 {@code CropBlock}
 * 的 {@code getMaxAge()} 返回 7，属性也定义成 0..7），子类只能缩小实用范围。
 * 第一次交的版本用了实例字段，直接 NPE 崩了。
 */
public class HerbCropBlock extends CropBlock {

    /** 原版 AGE 是 0..7，这里保持一致，避免和 CropBlock 的状态定义冲突。 */
    public static final int MAX_AGE = 7;
    public static final IntegerProperty AGE = IntegerProperty.create("age", 0, MAX_AGE);

    private final int lastStage;
    private final Supplier<? extends Item> seedItem;
    @Nullable
    private final Supplier<? extends Block> matureBlock;

    public HerbCropBlock(int lastStage,
                         Supplier<? extends Item> seedItem,
                         @Nullable Supplier<? extends Block> matureBlock,
                         Properties properties) {
        super(properties);
        // 下限 1：至少两级，否则"长到头"和"种下"没区别
        this.lastStage = Math.min(Math.max(lastStage, 1), MAX_AGE);
        this.seedItem = seedItem;
        this.matureBlock = matureBlock;
    }

    @Override
    public MapCodec<? extends CropBlock> codec() {
        return simpleCodec(p -> new HerbCropBlock(this.lastStage, this.seedItem, this.matureBlock, p));
    }

    @Override
    protected IntegerProperty getAgeProperty() {
        return AGE;
    }

    @Override
    public int getMaxAge() {
        return this.lastStage;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(AGE);
    }

    /**
     * 长到头之后：把它替换成本体成品植物方块。
     *
     * <p>原版 {@code CropBlock.randomTick} 在 {@code age >= maxAge} 时什么都不做，
     * 所以这里用自己的 randomTick：先走原版那套（含光照/湿润度计算），
     * 真到顶了再「结果」。
     */
    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (this.isMaxAge(state)) {
            // 已经长到最高一级，攒一次随机刻就换成成品植物
            if (level.canSeeSky(pos) || level.getRawBrightness(pos, 0) >= 8) {
                this.growToMature(level, pos);
            }
            return;
        }
        // 没到顶：完全交给原版逻辑（生长速度、肥力、四周同类加成全部沿用）
        super.randomTick(state, level, pos, random);
    }

    @Override
    protected boolean isRandomlyTicking(BlockState state) {
        // 即使长到顶也要 tick（为了"结果"），所以永远 true
        return true;
    }

    /** 骨粉：没到顶就按原版推进；到顶直接结果。 */
    @Override
    public void performBonemeal(ServerLevel level, RandomSource random, BlockPos pos, BlockState state) {
        if (this.isMaxAge(state) && this.matureBlock != null) {
            this.growToMature(level, pos);
            return;
        }
        super.performBonemeal(level, random, pos, state);
    }

    private void growToMature(ServerLevel level, BlockPos pos) {
        Block mature = this.matureBlock == null ? null : this.matureBlock.get();
        if (mature == null || mature == this) {
            return;
        }
        BlockState matureState = mature.defaultBlockState();

        if (mature instanceof DoublePlantBlock) {
            // 两格高植物（草木樨）：能放就放，放不下就原地等着，别把作物吞掉
            BlockPos above = pos.above();
            BlockState aboveState = level.getBlockState(above);
            // 上方要么能替换，要么已经是这株自己的上半部分（重复进入时不算被占）
            boolean aboveFree = aboveState.canBeReplaced() || aboveState.getBlock() == mature;

            // 注意：canSurvive 必须在**动任何方块之前**判断，
            // 否则先 setBlock 会触发邻居更新，把上下文搅乱
            if (aboveFree && matureState.canSurvive(level, pos)) {
                // placeAt 内部会分别对上下两格 setBlock，不需要我预先清空
                DoublePlantBlock.placeAt(level, matureState, pos, 3);
                // 来源标记跟着走：收割时靠它区分"种出来的(1~3)"和"野生的(0~2)"
                if (com.plank.meds_and_herbs.farming.CropOriginTracker.isPlantedByPlayer(level, pos)) {
                    com.plank.meds_and_herbs.farming.CropOriginTracker.markPlanted(level, above);
                }
            }
            // 放不下的情况：保持最高一级作物形态，等上方腾空后下一次随机刻再试
            return;
        }

        if (matureState.canSurvive(level, pos)) {
            level.setBlock(pos, matureState, 3);
        }
    }

    /** 中键取方块给种子。 */
    @Override
    public ItemStack getCloneItemStack(LevelReader level, BlockPos pos, BlockState state) {
        return new ItemStack(this.seedItem.get());
    }

    /** 原版用它决定「种下时手上拿的种子」以及破坏时掉什么，这里给我们的种子。 */
    @Override
    protected Item getBaseSeedId() {
        return this.seedItem.get();
    }

    /** 给掉落逻辑用：这个作物一共长几级。 */
    public int getLastStage() {
        return this.lastStage;
    }

    @Nullable
    public Block getMatureBlock() {
        return this.matureBlock == null ? null : this.matureBlock.get();
    }

    public Item getSeedItem() {
        return this.seedItem.get();
    }
}
