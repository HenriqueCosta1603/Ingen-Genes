package com.ingen.ingengenes.client.vanilla;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.ChestedHorseModel;
import net.minecraft.client.model.HorseModel;
import net.minecraft.client.model.SheepModel;
import net.minecraft.client.model.WolfModel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.AbstractHorseRenderer;
import net.minecraft.client.renderer.entity.CowRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.MushroomCowRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.SheepRenderer;
import net.minecraft.client.renderer.entity.WolfRenderer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.FastColor;
import net.minecraft.world.entity.Crackiness;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.animal.Cow;
import net.minecraft.world.entity.animal.MushroomCow;
import net.minecraft.world.entity.animal.Sheep;
import net.minecraft.world.entity.animal.Wolf;
import net.minecraft.world.entity.animal.horse.AbstractChestedHorse;
import net.minecraft.world.entity.animal.horse.Horse;
import net.minecraft.world.entity.animal.horse.Markings;
import net.minecraft.world.entity.animal.horse.Variant;
import net.minecraft.world.item.AnimalArmorItem;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.DyedItemColor;

/**
 * The game's own animals with new shapes and coats. Only what is drawn changes: the animals stay the game's, with all they do.
 * Each renderer goes on from the game's where it can, so that what other mods look for is still there.
 */
public final class VanillaRenderers {
    private VanillaRenderers() {
    }

    /** how a loader takes a renderer for a type of entity */
    public interface Register {
        <T extends Entity> void accept(EntityType<? extends T> type, EntityRendererProvider<T> renderer);
    }

    public static void register(Register register) {
        register.accept(EntityType.COW, CowLook::new);
        register.accept(EntityType.MOOSHROOM, MooshroomLook::new);
        register.accept(EntityType.SHEEP, SheepLook::new);
        register.accept(EntityType.WOLF, WolfLook::new);
        register.accept(EntityType.HORSE, HorseLook::new);
        register.accept(EntityType.DONKEY, context -> new ChestedLook<>(context, "donkey", .87F));
        register.accept(EntityType.MULE, context -> new ChestedLook<>(context, "mule", .92F));
    }

    private static final class CowLook extends CowRenderer {
        private static final ResourceLocation COW = VanillaShape.texture("cow/cow.png");

        CowLook(EntityRendererProvider.Context context) {
            super(context);
            model = new CowShape<>(VanillaShape.load(context, "cow"));
        }

        @Override
        public ResourceLocation getTextureLocation(Cow cow) {
            return COW;
        }
    }

    private static final class MooshroomLook extends MushroomCowRenderer {
        private static final ResourceLocation RED = VanillaShape.texture("cow/red_mooshroom.png");
        private static final ResourceLocation BROWN = VanillaShape.texture("cow/brown_mooshroom.png");

        MooshroomLook(EntityRendererProvider.Context context) {
            super(context);
            model = new CowShape<>(VanillaShape.load(context, "cow"));
        }

        @Override
        public ResourceLocation getTextureLocation(MushroomCow cow) {
            return cow.getVariant() == MushroomCow.MushroomType.BROWN ? BROWN : RED;
        }
    }

    private static final class SheepLook extends SheepRenderer {
        private static final ResourceLocation SHEEP = VanillaShape.texture("sheep/sheep.png");

        SheepLook(EntityRendererProvider.Context context) {
            super(context);
            model = new SheepShape(VanillaShape.load(context, "sheep"));
            layers.clear();
            addLayer(new Wool(this, new SheepShape(VanillaShape.load(context, "sheep_wool"))));
        }

        @Override
        public ResourceLocation getTextureLocation(Sheep sheep) {
            return SHEEP;
        }
    }

    /** the wool: gone when shorn, in the colour of the dye, or in all of them in turn under the name jeb_ */
    private static final class Wool extends RenderLayer<Sheep, SheepModel<Sheep>> {
        private static final ResourceLocation WOOL = VanillaShape.texture("sheep/sheep_fur.png");
        private final SheepShape wool;

        Wool(RenderLayerParent<Sheep, SheepModel<Sheep>> parent, SheepShape wool) {
            super(parent);
            this.wool = wool;
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, Sheep sheep, float swing, float amount, float partial, float age, float yaw, float pitch) {
            if (sheep.isSheared()) return;
            if (sheep.isInvisible()) {
                if (!Minecraft.getInstance().shouldEntityAppearGlowing(sheep)) return;
                getParentModel().copyPropertiesTo(wool);
                wool.prepareMobModel(sheep, swing, amount, partial);
                wool.setupAnim(sheep, swing, amount, age, yaw, pitch);
                wool.renderToBuffer(pose, buffers.getBuffer(RenderType.outline(WOOL)), light, LivingEntityRenderer.getOverlayCoords(sheep, 0), 0xFF000000);
                return;
            }
            int color;
            if (sheep.hasCustomName() && "jeb_".equals(sheep.getName().getString())) {
                int step = sheep.tickCount / 25 + sheep.getId();
                int count = DyeColor.values().length;
                color = FastColor.ARGB32.lerp((sheep.tickCount % 25 + partial) / 25F,
                        Sheep.getColor(DyeColor.byId(step % count)), Sheep.getColor(DyeColor.byId((step + 1) % count)));
            } else {
                color = Sheep.getColor(sheep.getColor());
            }
            coloredCutoutModelCopyLayerRender(getParentModel(), wool, WOOL, pose, buffers, light, sheep, swing, amount, age, yaw, pitch, partial, color);
        }
    }

    private static final class WolfLook extends WolfRenderer {
        private final Map<ResourceLocation, ResourceLocation> coats = new HashMap<>();
        private final ResourceManager manager;

        WolfLook(EntityRendererProvider.Context context) {
            super(context);
            manager = context.getResourceManager();
            model = new WolfShape(VanillaShape.load(context, "wolf"));
            layers.clear();
            addLayer(new WolfArmour(this, new WolfShape(VanillaShape.load(context, "wolf_armor"))));
            addLayer(new Collar(this, new WolfShape(VanillaShape.load(context, "wolf_collar"))));
        }

        @Override
        public ResourceLocation getTextureLocation(Wolf wolf) {
            return VanillaShape.texture(manager, coats, wolf.getTexture(), wolf.isTame() ? "wolf/wolf_tame.png" : wolf.isAngry() ? "wolf/wolf_angry.png" : "wolf/wolf.png");
        }
    }

    private abstract static class OverWolf extends RenderLayer<Wolf, WolfModel<Wolf>> {
        final WolfShape shape;

        OverWolf(RenderLayerParent<Wolf, WolfModel<Wolf>> parent, WolfShape shape) {
            super(parent);
            this.shape = shape;
        }

        void pose(Wolf wolf, float swing, float amount, float partial, float age, float yaw, float pitch) {
            getParentModel().copyPropertiesTo(shape);
            shape.prepareMobModel(wolf, swing, amount, partial);
            shape.setupAnim(wolf, swing, amount, age, yaw, pitch);
        }

        void draw(PoseStack pose, MultiBufferSource buffers, RenderType type, int light, int color) {
            shape.renderToBuffer(pose, buffers.getBuffer(type), light, OverlayTexture.NO_OVERLAY, color);
        }
    }

    private static final class Collar extends OverWolf {
        private static final ResourceLocation COLLAR = VanillaShape.texture("wolf/wolf_collar.png");

        Collar(RenderLayerParent<Wolf, WolfModel<Wolf>> parent, WolfShape shape) {
            super(parent, shape);
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, Wolf wolf, float swing, float amount, float partial, float age, float yaw, float pitch) {
            if (!wolf.isTame() || wolf.isInvisible()) return;
            pose(wolf, swing, amount, partial, age, yaw, pitch);
            draw(pose, buffers, RenderType.entityCutoutNoCull(COLLAR), light, wolf.getCollarColor().getTextureDiffuseColor());
        }
    }

    private static final class WolfArmour extends OverWolf {
        private static final ResourceLocation PLATES = VanillaShape.texture("wolf/wolf_armor.png");
        private static final ResourceLocation DYED = VanillaShape.texture("wolf/wolf_armor_overlay.png");
        private static final Map<Crackiness.Level, ResourceLocation> CRACKS = Map.of(
                Crackiness.Level.LOW, VanillaShape.texture("wolf/wolf_armor_crackiness_low.png"),
                Crackiness.Level.MEDIUM, VanillaShape.texture("wolf/wolf_armor_crackiness_medium.png"),
                Crackiness.Level.HIGH, VanillaShape.texture("wolf/wolf_armor_crackiness_high.png"));

        WolfArmour(RenderLayerParent<Wolf, WolfModel<Wolf>> parent, WolfShape shape) {
            super(parent, shape);
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, Wolf wolf, float swing, float amount, float partial, float age, float yaw, float pitch) {
            if (!wolf.hasArmor()) return;
            ItemStack stack = wolf.getBodyArmorItem();
            if (!(stack.getItem() instanceof AnimalArmorItem armor) || armor.getBodyType() != AnimalArmorItem.BodyType.CANINE) return;
            pose(wolf, swing, amount, partial, age, yaw, pitch);
            draw(pose, buffers, RenderType.entityCutoutNoCull(PLATES), light, -1);
            if (stack.is(ItemTags.DYEABLE)) {
                int dye = DyedItemColor.getOrDefault(stack, 0);
                if (FastColor.ARGB32.alpha(dye) != 0) draw(pose, buffers, RenderType.entityCutoutNoCull(DYED), light, FastColor.ARGB32.opaque(dye));
            }
            ResourceLocation cracks = CRACKS.get(Crackiness.WOLF_ARMOR.byDamage(stack));
            if (cracks != null) draw(pose, buffers, RenderType.entityTranslucent(cracks), light, -1);
        }
    }

    private static final class HorseLook extends AbstractHorseRenderer<Horse, HorseModel<Horse>> {
        private static final Map<Variant, ResourceLocation> COATS = new EnumMap<>(Map.of(
                Variant.WHITE, coat("white"), Variant.CREAMY, coat("creamy"), Variant.CHESTNUT, coat("chestnut"), Variant.BROWN, coat("brown"),
                Variant.BLACK, coat("black"), Variant.GRAY, coat("gray"), Variant.DARK_BROWN, coat("darkbrown")));

        private static ResourceLocation coat(String name) {
            return VanillaShape.texture("horse/horse_" + name + ".png");
        }

        HorseLook(EntityRendererProvider.Context context) {
            super(context, new HorseShape(VanillaShape.load(context, "horse")), 1.1F);
            addLayer(new Marks(this));
            addLayer(new HorseArmour(this, new HorseShape(VanillaShape.load(context, "horse_armor")), context.getResourceManager()));
        }

        @Override
        public ResourceLocation getTextureLocation(Horse horse) {
            return COATS.get(horse.getVariant());
        }
    }

    private static final class Marks extends RenderLayer<Horse, HorseModel<Horse>> {
        private static final Map<Markings, ResourceLocation> MARKS = new EnumMap<>(Map.of(
                Markings.WHITE, VanillaShape.texture("horse/horse_markings_white.png"), Markings.WHITE_FIELD, VanillaShape.texture("horse/horse_markings_whitefield.png"),
                Markings.WHITE_DOTS, VanillaShape.texture("horse/horse_markings_whitedots.png"), Markings.BLACK_DOTS, VanillaShape.texture("horse/horse_markings_blackdots.png")));

        Marks(RenderLayerParent<Horse, HorseModel<Horse>> parent) {
            super(parent);
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, Horse horse, float swing, float amount, float partial, float age, float yaw, float pitch) {
            ResourceLocation mark = MARKS.get(horse.getMarkings());
            if (mark == null || horse.isInvisible()) return;
            VertexConsumer buffer = buffers.getBuffer(RenderType.entityTranslucent(mark));
            getParentModel().renderToBuffer(pose, buffer, light, LivingEntityRenderer.getOverlayCoords(horse, 0));
        }
    }

    private static final class HorseArmour extends RenderLayer<Horse, HorseModel<Horse>> {
        private final HorseShape shape;
        private final ResourceManager manager;
        private final Map<ResourceLocation, ResourceLocation> kinds = new HashMap<>();

        HorseArmour(RenderLayerParent<Horse, HorseModel<Horse>> parent, HorseShape shape, ResourceManager manager) {
            super(parent);
            this.shape = shape;
            this.manager = manager;
        }

        @Override
        public void render(PoseStack pose, MultiBufferSource buffers, int light, Horse horse, float swing, float amount, float partial, float age, float yaw, float pitch) {
            ItemStack stack = horse.getBodyArmorItem();
            if (!(stack.getItem() instanceof AnimalArmorItem armor) || armor.getBodyType() != AnimalArmorItem.BodyType.EQUESTRIAN) return;
            getParentModel().copyPropertiesTo(shape);
            shape.prepareMobModel(horse, swing, amount, partial);
            shape.setupAnim(horse, swing, amount, age, yaw, pitch);
            int color = stack.is(ItemTags.DYEABLE) ? FastColor.ARGB32.opaque(DyedItemColor.getOrDefault(stack, DyedItemColor.LEATHER_COLOR)) : -1;
            ResourceLocation kind = VanillaShape.texture(manager, kinds, armor.getTexture(), "horse/armor/horse_armor_iron.png");
            shape.renderToBuffer(pose, buffers.getBuffer(RenderType.entityCutoutNoCull(kind)), light, OverlayTexture.NO_OVERLAY, color);
        }
    }

    private static final class ChestedLook<T extends AbstractChestedHorse> extends AbstractHorseRenderer<T, ChestedHorseModel<T>> {
        private final ResourceLocation coat;

        ChestedLook(EntityRendererProvider.Context context, String name, float scale) {
            super(context, new ChestedShape<>(VanillaShape.load(context, name)), scale);
            coat = VanillaShape.texture("horse/" + name + ".png");
        }

        @Override
        public ResourceLocation getTextureLocation(T horse) {
            return coat;
        }
    }
}
