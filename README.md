# แบบจำลอง 3 มิติ ภูมิประเทศและท้องทะเล — แผนผังภูมินิเวศภาคใต้

Interactive 3D terrain and bathymetry model of the study area of the Southern Thailand Ecoregion Plan (โครงการจัดทำแผนผังภูมินิเวศภาคใต้, FY2027): 14 provinces and their provincial sea zones.

**เปิดดู:** https://tnagrfx.github.io/southern-esp-3d/ (เปิดแล้วโหลดแบบจำลองพร้อมพื้นที่โดยรอบทันที)

| ไฟล์ | เนื้อหา |
|---|---|
| `index.html` | พื้นที่ศึกษา + พื้นที่ข้างเคียง จัตุรัสราว 1,210 × 1,210 กม. (94.3–105.3°E, 2.9–13.7°N) |
| `model/southern-ecoregion-3d.html` | เฉพาะพื้นที่ศึกษา กริด Web Mercator 500 ม. (ไฟล์เดียว ข้อมูลฝังในไฟล์) |
| `videos/` | วิดีโอหมุนกล้องจากทิศตะวันตกเฉียงใต้ผ่านทิศใต้ไปทิศตะวันออกเฉียงใต้ 5 วินาที 1080p |
| `scripts/` | สคริปต์สร้างข้อมูล หน้าเว็บ และวิดีโอ |

## ความสามารถ
- ภาพคลุม 3 แบบ: สีตามชั้นความสูง/ความลึก, ภาพถ่ายดาวเทียม (Esri World Imagery), OpenStreetMap — 2 แบบหลังโหลดแผ่นภาพจากอินเทอร์เน็ตขณะเปิดดู
- ชั้นความสูงบนบก 0/5/10/25/50/100/200/400/800/>1,000 ม. (ตามเกณฑ์ประเภทภูมินิเวศภาคกลาง); ชั้นความลึก 0/5/10/20/30/40/50/100/>200 ม.
- ผิวน้ำทะเลระดับ 0.00 ม. (ปรับความทึบได้), เส้นเขตจังหวัดบนบกและในทะเลแบบ dash-dot-dot, ชื่อจังหวัด
- ตัวคูณความสูง ×1–×10 (ค่าเริ่ม ×4) และตัวคูณความลึกทะเลเพิ่ม ×1–×5 (เฉพาะความลึก 0–200 ม.)
- แสงขนานติดกล้อง (ด้านหน้าเฉียงซ้าย กดลง 45°), ชี้เมาส์อ่านจังหวัด พิกัด ความสูง/ความลึกและช่วงชั้น, บันทึกภาพ PNG
- ต้องเปิดผ่านเว็บ (GitHub Pages) หรือไฟล์ในเครื่องที่ต่ออินเทอร์เน็ต (three.js 0.160 จาก jsDelivr)

## ข้อมูลและข้อควรระวัง
- **บก:** Copernicus DEM GLO-30 (DSM รวมเรือนยอดไม้และอาคาร) เฉลี่ยเป็น 500 ม.; ค่าติดลบบนบกปรับเป็น 0. © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. (ดัดแปลง)
- **ทะเลและพื้นที่โดยรอบ:** GEBCO Compilation Group (2026) GEBCO_2026 Grid, doi:10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa — ในเขตทะเลศึกษาราวร้อยละ 80 เป็นค่าประมาณจากแรงโน้มถ่วงดาวเทียม ใช้ดูภาพรวมเท่านั้น **ห้ามใช้เพื่อการเดินเรือ**
- **ระดับ 0.00 ม.:** อ้างอิงจีออยด์ EGM2008 ใกล้เคียงระดับทะเลปานกลาง (รทก.) ต่างได้ราว 1 ม.
- **ขอบเขตจังหวัดบก:** OCHA COD-AB Thailand (CC BY-IGO). **เขตทะเลจังหวัด:** ดิจิไทซ์จากแผนที่ ทช. (2563) — ข้อมูลไม่เป็นทางการ ไม่ใช่แนวเขตตามกฎหมาย
- **ภาพคลุม:** Esri World Imagery (Esri, Maxar, Earthstar Geographics); © OpenStreetMap contributors (ODbL)

## สร้างใหม่
1. `scripts/prep.py` (rasterio, geopandas; แก้ตัวแปร `B` ให้ชี้โฟลเดอร์ GIS ของโครงการ) → `scripts/pack.py` → `scripts/build.py` (แทนข้อมูลลง `template.html`)
2. พื้นที่โดยรอบ: `scripts/gebco_ctx.py` (อ่านเฉพาะช่วงจาก CEDA) → `scripts/prep_ctx.py` → `scripts/build_ctx.py`
3. วิดีโอ: `scripts/make_render_src.py <html> [ไฟล์ผลลัพธ์] [ctx]` → `VIDPARAMS=… python3 scripts/vid.py frames 0 150 <โฟลเดอร์>` (Playwright) → `ffmpeg -framerate 30 -i f%04d.jpg -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p`

ข้อมูลต้นฉบับ (DEM, GPKG) ไม่อยู่ใน repo นี้ เก็บในโฟลเดอร์ GIS ของโครงการ
