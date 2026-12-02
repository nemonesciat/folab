# nv-rs report: faces stay lit when the body around them is in shadow

**What happens**
With sun shadows on, a character's body takes shadows correctly, but their face and head do not.
A character standing in shade has shaded shoulders and a bright face, as if the head were in full sun.
The same happens on the player in third person and on every NPC I've looked at.

**Expected**
The head should darken with the rest of the body when it's in the shadow of the character's own body, another
character, or the world (a building, a tree, a roof). The original game's shadows don't reach this far, but
in nv-rs the body receives them and the head is the only part that doesn't, so it stands out.

**Settings** (from the F12 report's place.txt)
`new lighting=true sun shadows=true characters cast=true`: bSunShadows, bSunShadowsCharacters and
bSunLightFromSky on, Vulkan (wgpu) renderer.

**Where** (F12 report 001)
- worldspace 0x0a000800 (a mod's own outdoor world), cell grid (22, -7), position 91993 -28651 582
- view: pitch 17.4, heading 55.2; game hour 10.30; weather 0x0200eeb0
- console: `cow FOLabWaikiki 22 -7; player.setpos x 91993; player.setpos y -28651; player.setpos z 582; set gamehour to 10.30`

I haven't checked this in a vanilla save yet. Any NPC standing in the shade of a building at midday (in
Goodsprings, say) should show whether it happens without mods.

**A guess at the cause** (from the outside, not from the code)
Heads are separate skinned shapes drawn with the skin/face shader: the FaceGen head mesh plus hair,
eyes and headgear. Bodies and clothing get the shadowed lit variant. My guess is that the head's shader
path has no shadow-receiving variant, or never samples the sun's shadow map. Your log says
`lit variants waiting, failed (0, 0)`, so nothing reports a failure. It looks as if the head is never
asked to receive shadows at all.

**Attached**: picture.bmp, place.txt and log.txt from `userdata\reports\001`.
