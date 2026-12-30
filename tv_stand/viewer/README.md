# TV stand viewer

React + TypeScript + Vite, rendering with three.js through React Three Fiber and drei.
Hover a part for its name, spec and size; click the TV to tilt it; **Take apart**; switch versions v5–v22.

```bash
npm install
npm run dev        # http://localhost:5173, live reload
npm run build      # static site in dist/ (serve it; opening the file directly can't load the models)
```

## Files
- `src/App.tsx`: page layout, version picker, buttons, tooltip, lights and camera controls
- `src/Stand.tsx`: loads one version's model and handles hover, tilt and take apart
- `src/TiltPanel.tsx`: the TV angle panel and its "Show me" demo
- `public/models/<ver>.glb|json`: the model and its part data
- `src/Room.tsx`: the room. The TV stand, the desk (`d1`) and the clothes rack (`rack`, from `../../clothes_rack`), the headboard shelf (`bed`, from `../../bed_shelf`), the drying rack (`dry`, from `../../drying_rack`) and the makeup table (`makeup`, from `../../makeup_table`) each have a place in it and a tab

## Add or update a version
From `tv_stand/`:
```bash
npx -y forma-3d eval --strict --unit mm --scene --out tv_stand_v22_preview.glb tv_stand_v22.forma
python3 make_preview.py v22 --data     # copies the glb + writes labels/tilt/take-apart data
```
For a new version, also add it to `VERSIONS` in `src/types.ts`.

## Using it
- **Click** a part: the camera flies in, the rest fades, dimension lines (cm) and its screw points show.
- **Double-click** a part: see it on its own, with full detail.
- **Screw points** button: numbered markers on every screw; click one for size, length, what it clamps, torque guide.
- **Walk**: stand in the room at eye level; W A S D, the arrow keys or the on-screen arrows move, dragging looks around. Press it again to leave.
- **Night time** (options panel) turns the daylight off: moon in the window, glowing screens, a dimmed warm ceiling light, the floor lamp and the headboard's light strip. Taking apart and the stress heatmap keep their even light.
- **Take apart / Put together**: screws unscrew and line up, then parts come off stage by stage (and back), with a parts list.
- **Animations and video**: off = no motion, no camera glide, video paused.
- `?debug` in the URL exposes `window.__viewer` (scene, camera, controls) for automated checks.
