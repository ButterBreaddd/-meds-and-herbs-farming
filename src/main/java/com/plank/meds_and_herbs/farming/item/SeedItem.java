package com.plank.meds_and_herbs.farming.item;

import com.plank.meds_and_herbs.farming.CropOriginTracker;

import java.util.function.Supplier;

import net.minecraft.advancements.CriteriaTriggers;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.FarmBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;

/**
 * 种子：对着耕地/泥土右键，在上方种下对应的分阶段作物。
 *
 * <p>判定对齐 1.20.1 的 PlantingSeedsProcedure：目标格必须可替换，且作物方块能立在上面
 * （BushBlock 默认判定 = 泥土类或耕地）。
 */
public class SeedItem extends Item {

    private final Supplier<? extends Block> cropBlock;

    public SeedItem(Supplier<? extends Block> cropBlock, Properties properties) {
        super(properties);
        this.cropBlock = cropBlock;
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        BlockPos clickedPos = context.getClickedPos();
        BlockPos placePos = clickedPos.relative(context.getClickedFace());

        Block crop = this.cropBlock.get();
        if (crop == null) {
            return InteractionResult.PASS;
        }
        BlockState cropState = crop.defaultBlockState();

        // 只能种在耕地上。这里显式查一次，不单靠 canSurvive ——
        // canSurvive 会先问 canSustainPlant，别的 mod 可能抢答成 true。
        if (!(level.getBlockState(clickedPos).getBlock() instanceof FarmBlock)) {
            return InteractionResult.FAIL;
        }
        if (!level.getBlockState(placePos).canBeReplaced() || !cropState.canSurvive(level, placePos)) {
            return InteractionResult.FAIL;
        }
        if (context.getPlayer() != null && !level.mayInteract(context.getPlayer(), placePos)) {
            return InteractionResult.FAIL;
        }

        // 客户端只回成功，真正落地在服务端做，避免双端各放一次
        if (level.isClientSide()) {
            return InteractionResult.SUCCESS;
        }

        level.setBlock(placePos, cropState, 3);
        // 记下这是玩家种的：作物长熟后会自动转成成品方块，收的时候要靠这条记录区分
        // 「种出来的（1~3）」和「野生的（0~2）」
        if (level instanceof net.minecraft.server.level.ServerLevel serverLevel) {
            CropOriginTracker.markPlanted(serverLevel, placePos);
        }
        level.gameEvent(GameEvent.BLOCK_PLACE, placePos, GameEvent.Context.of(context.getPlayer(), cropState));
        level.playSound(null, placePos, SoundEvents.CROP_PLANTED, SoundSource.BLOCKS, 1.0F, 1.0F);

        if (context.getPlayer() instanceof ServerPlayer serverPlayer) {
            CriteriaTriggers.PLACED_BLOCK.trigger(serverPlayer, placePos, context.getItemInHand());
        }

        if (context.getPlayer() == null || !context.getPlayer().hasInfiniteMaterials()) {
            context.getItemInHand().shrink(1);
        }
        return InteractionResult.CONSUME;
    }

    public Block getCropBlock() {
        return this.cropBlock.get();
    }
}
