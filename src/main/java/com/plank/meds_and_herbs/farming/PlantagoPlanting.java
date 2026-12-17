package com.plank.meds_and_herbs.farming;

import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.FarmBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * 车前草：用<b>车前草叶</b>直接种，种下的是 {@code plantago_crop}（有 4 个生长阶段）。
 *
 * <p>为什么不用种子：1.20.1 原作里车前草就没有种子（只有野生 + 叶子当材料），
 * 用户也明确要求「直接用车前草叶种植」。所以这里把叶子当种子用，
 * 种下去长成 {@code plantago_crop}，到顶后自然变成本体的 {@code plantago} 成品。
 *
 * <p>限制：<b>只能种在耕地上</b>（和本模组其他作物一致）。
 */
@EventBusSubscriber(modid = MedsAndHerbsFarming.MODID)
public final class PlantagoPlanting {

    private static final ResourceLocation PLANTAGO_CROP =
            ResourceLocation.fromNamespaceAndPath(MedsAndHerbsFarming.MODID, "plantago_crop");
    private static final ResourceLocation PLANTAGO_LEAF =
            ResourceLocation.fromNamespaceAndPath(MedsAndHerbsFarming.PARENT_MODID, "plantago_leaf");

    private PlantagoPlanting() {
    }

    @SubscribeEvent
    public static void onRightClickBlock(PlayerInteractEvent.RightClickBlock event) {
        Level level = event.getLevel();
        ItemStack stack = event.getItemStack();

        Item leaf = net.minecraft.core.registries.BuiltInRegistries.ITEM.get(PLANTAGO_LEAF);
        if (leaf == net.minecraft.world.item.Items.AIR || !stack.is(leaf)) {
            return;
        }

        BlockPos clicked = event.getPos();
        BlockPos placePos = clicked.relative(event.getFace());

        // 只能种在耕地上
        if (!(level.getBlockState(clicked).getBlock() instanceof FarmBlock)) {
            return;
        }

        Block crop = LazyBlocks.get(PLANTAGO_CROP);
        if (crop == null) {
            return;
        }
        BlockState cropState = crop.defaultBlockState();
        if (!level.getBlockState(placePos).canBeReplaced() || !cropState.canSurvive(level, placePos)) {
            return;
        }
        if (event.getEntity() != null && !level.mayInteract(event.getEntity(), placePos)) {
            return;
        }

        if (level.isClientSide()) {
            // 客户端只回成功，别双端各种一次
            event.setCancellationResult(InteractionResult.SUCCESS);
            event.setCanceled(true);
            return;
        }

        level.setBlock(placePos, cropState, 3);
        level.playSound(null, placePos, SoundEvents.CROP_PLANTED, SoundSource.BLOCKS, 1.0F, 1.0F);

        // 记录来源：收割时按"种出来的"给 1~3 个种子（车前草给叶子）
        if (level instanceof ServerLevel serverLevel) {
            CropOriginTracker.markPlanted(serverLevel, placePos);
        }

        if (!event.getEntity().hasInfiniteMaterials()) {
            stack.shrink(1);
        }

        event.setCancellationResult(InteractionResult.CONSUME);
        event.setCanceled(true);
    }
}
