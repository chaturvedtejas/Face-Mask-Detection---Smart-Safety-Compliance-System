# Face Mask Detection

Checks faces from a camera for a mask and shows the results in a React dashboard.

![Dashboard](docs/dashboard.png)

## What it does

- Marks each face: **Proper Mask**, **Improper Mask**, **No Mask** or **Unsure**
- Shows names of people you registered (optional)
- Saves one result per visit in SQLite, not one per video frame
- Dashboard with live video, charts and a search by name

## Run it

You need Python 3.10+ and Node 20+. The trained model is included.

```bash
cd frontend
npm install
npm run build
```

```bash
cd backend
pip install -r requirements.txt
python app.py        # open http://localhost:5000
```

Use a video file in place of the webcam: `CAMERA=my_video.mp4 python app.py`.
While you work on the dashboard, run `npm run dev` and open http://localhost:5173.

To recognise a person by name:

```bash
cd backend
python get_face_model.py                    # 37 MB, once
python register_face.py "Full Name" photo.jpg
```

## How it works

YuNet finds the faces. A small MobileNetV3 network, fine-tuned for this project, checks each face. SFace compares it with registered people. A result is saved only when it stays the same for 3 frames.

## How good is it?

Tested on 482 faces from 162 photos that were not used in training ([details](backend/models/metrics.json)):

| Result | F1 score | Test faces |
|---|---|---|
| Proper Mask | 0.976 | 395 |
| No Mask | 0.917 | 70 |
| Improper Mask | **0.526** | 17 |
| All (accuracy) | 95.0% | 482 |

"Improper Mask" is weak because the dataset has very few examples. With the face finder included, 386 of the 482 faces were found, and 345 got the right label.

To train it again: `pip install -r requirements-train.txt`, then `python train_mask_model.py path/to/dataset` in `backend/`.

## API

- `GET /video_feed` – live video
- `GET /api/stats` – totals, results by type, today's violations by hour
- `GET /api/logs?limit=100&person=name` – latest results

## Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

## Limits

- There is **no login**, so it only accepts connections from your own computer.
- It stores names. Ask people first, and check your local privacy law.
- Recognising people who wear a mask is less reliable. This was not measured.
- The live check used a video file, not a real webcam.
- It uses the same model as my [Smart Safety System](https://github.com/chaturvedtejas/Smart-Safety-System-SSS-), which adds email alerts and photos of violations.
