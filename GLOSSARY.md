# ESP Touch Panel

A battery-powered touch and voice device for Home Assistant. Its screen shows dashboards of controllable tiles, and it switches dashboards as it moves between rooms.

## Language

**Panel**:
The physical device: touch screen, microphones, speaker and battery.
_Avoid_: Satellite, display, gadget

**Owner**:
The person who owns the Panel and runs Home Assistant: they set it up, build its Dashboards and use it.
_Avoid_: User, admin, you

**Dashboard**:
A named, user-configured screen of Tiles, built in Home Assistant and shown on the Panel.
_Avoid_: Page, view, screen

**Home dashboard**:
The one Dashboard that is always present and shown when no Room is detected.
_Avoid_: Home page, default screen

**Layout**:
The arrangement of Tiles on a Dashboard, in a 2×2 grid of Cells.
_Avoid_: Template, grid

**Cell**:
One quarter of the Dashboard area; the unit a Tile occupies.
_Avoid_: Square, slot, quadrant

**Tile**:
A touch target on a Dashboard that spans one, two or four Cells and represents one entity or function.
_Avoid_: App, widget, button, card

**Nickname**:
An optional short name (up to 20 characters) the owner gives a Tile, shown in place of the entity's own Home Assistant name on the Tile and as the title of its Detail view.
_Avoid_: Label, alias (an alias is something Assist listens for), short name

**Tile icon**:
The small picture on a Tile, chosen by the owner from a curated set of Home Assistant (Material Design) icons, or by default the entity's own icon or one for its kind.
_Avoid_: Glyph, symbol, image

**Tile colour**:
One of 16 named colours the owner gives a Tile. On a Tile that can be switched on, it fills the Tile while on and the Tile is grey when off; on a Tile that is never on (a Timer tile, List tile, sensor, scene, script or weather), it fills the Tile always. Without one, a switchable Tile is amber while on and a never-on Tile stays grey.
_Avoid_: Theme, accent, skin

**Touch Panel Editor**:
The Home Assistant sidebar page where the owner edits everything about the Panel: its Dashboards (Layout, Room, order), their Tiles (entity, Nickname, Tile icon, Tile colour) and the settings that apply to the whole home. It is the one place to edit; Home Assistant's own "Configure" dialog does not edit.
_Avoid_: Custom panel, config panel, options flow, Configure (a Panel is the device, not this page)

**Detail view**:
A full-Dashboard-area view that opens from a Tile for fine control, such as heating.
_Avoid_: Popup, modal, expanded tile

**Album art**:
The picture of the album or track that a media player is playing, shown in the middle of the media player's Detail view. Also called its "cover", which here never means a blind or garage door (Home Assistant's `cover` entities, which have no Tile).
_Avoid_: Cover (alone), thumbnail

**Timer tile**:
A Tile showing the countdowns of timers set by voice on the Panel; a finished timer raises a full-screen alert until touched.
_Avoid_: Clock, alarm

**List tile**:
A Tile showing a Home Assistant to-do list, such as the shopping list, whose items are ticked off by touch.
_Avoid_: Shopping tile, checklist

**Voice list**:
The one to-do list that a spoken "the list" refers to, chosen by the owner. It is separate from the List tile, which shows whichever list the Tile is bound to; "the shopping list" still means Home Assistant's built-in list.
_Avoid_: Default list, shopping list (alone)

**Safe area**:
The part of the screen clear of the rounded display corners, within which text and icons must stay readable.
_Avoid_: Margin, padding

**Quick settings**:
The strip opened by swiping down from the top edge, holding brightness, volume, mic mute and sleep.
_Avoid_: Control centre, drawer

**Volume**:
How loud the Panel's speaker is, as one percentage shared by Quick settings, the player's Detail view and the Panel speaker entity in Home Assistant. The music, the chime and spoken replies share the one speaker, so all of them follow it.
_Avoid_: Master volume, sound level

**Status bar**:
The thin strip along the top of the screen showing Panel-wide information such as battery, time and weather.
_Avoid_: Header, top bar

**Dashboard bar**:
The strip along the bottom showing which Dashboard is current and how many exist, used to swipe between them.
_Avoid_: Tab bar, pager

**Room**:
A place in the home that the Panel can detect it is in, and which can be linked to a Dashboard.
_Avoid_: Zone, area, location

**Pin**:
A user action that locks the current Dashboard so a change of Room does not switch it.
_Avoid_: Lock, hold

**Listening screen**:
A full-screen icon that replaces the Dashboard from the moment the Wake word (or a touch or key press) starts voice capture until the reply has finished, then gives way back to the Dashboard.
_Avoid_: Overlay, voice popup

**Wake word**:
The spoken phrase that starts voice capture; only listened for while the Panel is charging (USB power connected). The owner picks it from the stock models in a dropdown on the Panel's device in Home Assistant; "okay nabu" is the default.
_Avoid_: Hotword, trigger phrase

**Screenshot**:
A picture of everything the Panel's screen is showing at the moment it is asked for, including the Status bar, Dashboard bar and anything drawn over the Dashboard, viewed from the Panel's device in Home Assistant.
_Avoid_: Screen capture, snapshot, preview
