import sqlite3
from datetime import datetime, timedelta

DB_PATH = "focus_os.db"

SEED_TASKS = [
    # (phase, week, title, description, details, resources, expected_output)
    (
        0, 1,
        "Setup dev environment",
        "Install and configure the full ML development stack",
        """Install the following in a conda or venv environment:
- Python 3.11+
- PyTorch (with CUDA if GPU available, else CPU)
- ultralytics (YOLOv8)
- opencv-python
- deep-sort-realtime
- supervision (for visualization)
- wandb (experiment tracking)
- mlflow (optional)
- streamlit
- numpy, pandas, matplotlib

Set up Git repo with this structure:
/data, /models, /src, /notebooks, /demo, /reports

Test that YOLOv8 runs inference on a sample image:
```python
from ultralytics import YOLO
model = YOLO('yolov8n.pt')
model.predict('test.jpg', show=True)
```""",
        "https://docs.ultralytics.com | https://pytorch.org/get-started",
        "Screenshot of YOLOv8 running inference successfully on a test image",
    ),
    (
        0, 1,
        "Domain research — read 5 C-UAS papers",
        "Build foundational knowledge on counter-drone AI systems",
        """Read and take notes on these 5 papers/resources:
1. "A Survey of Anti-UAV Systems" — IEEE Access 2023
2. "You Only Look Once" — original YOLO paper (skim architecture section)
3. "Simple Online and Realtime Tracking with a Deep Association Metric" — DeepSORT paper
4. "ByteTrack: Multi-Object Tracking by Associating Every Detection Box"
5. "Drone vs Bird Detection Challenge" — AVSS 2020 paper

For each paper write 3 bullet notes:
- Core idea
- What's relevant to AEGIS
- One thing to implement or test

Save notes in /reports/literature_review.md""",
        "Google Scholar | arxiv.org | semantic scholar",
        "literature_review.md with notes on 5 papers",
    ),
    (
        0, 2,
        "Define project scope document",
        "Write a clear scope doc with threat classes, metrics, and constraints",
        """Write /reports/scope.md with these sections:

1. PROBLEM STATEMENT — what specific problem does AEGIS solve?
   (e.g. "detect and classify hostile drones approaching a secured perimeter in real-time")

2. DEPLOYMENT SCENARIO — choose one:
   - Airport perimeter defence
   - Military base perimeter
   - Critical infrastructure (power plant, stadium)

3. THREAT CLASSES (use exactly these 5):
   - HOSTILE_DRONE: fast, erratic, approaching perimeter
   - RECON_DRONE: slow, hovering, circling
   - FRIENDLY_DRONE: pre-registered, safe trajectory
   - BIRD: organic flight pattern
   - AIRCRAFT: high altitude, fixed-wing

4. SUCCESS METRICS:
   - YOLOv8 mAP@0.5 > 75%
   - Threat classification accuracy > 85%
   - Inference speed < 50ms per frame
   - LSTM trajectory ADE < 1.5 meters
   - Article views > 200

5. CONSTRAINTS:
   - No physical hardware (simulation only)
   - Runs on laptop (no RTX required)
   - Open-source datasets only""",
        "Your roadmap document",
        "/reports/scope.md — 1-2 pages",
    ),
    (
        1, 3,
        "Write Learn article outline + research",
        "Structure and research the article on AI counter-drone systems",
        """Article title: "The AI Arms Race in the Sky: How Machine Learning is Redefining Counter-Drone Defence"

Outline to write:
1. Hook — dramatic real-world drone incident (airport, conflict zone)
2. The Threat Landscape — why drones are #1 asymmetric threat in 2026
   - Stats: >1M consumer drones in EU, $X cost of airport disruptions
   - Case studies: Ukraine conflict, Gatwick Airport 2018, Houthi attacks
3. Why Traditional Methods Fail — radar (too slow for small drones), RF jamming (illegal civilian use), acoustic (noisy environments)
4. AI Enters the Picture — how computer vision solves this
   - Object detection: YOLO architecture explained simply
   - Multi-object tracking: how DeepSORT maintains drone identity
   - Trajectory prediction: where will it go next?
5. Key Players and Market — Anduril, Dedrone, Helsing, Skydio
   - Investment surge: defence tech VC 2025–2026
6. Ethical Considerations — LAWS debate, dual-use tech, civilian privacy
7. AEGIS Preview — your solution, what makes it different

Research: find 3 real statistics with sources for sections 2 and 4.
Write in /reports/article_draft.md""",
        "euronews.com | defensescoop.com | arxiv.org",
        "/reports/article_draft.md — full outline + research notes",
    ),
    (
        1, 4,
        "Publish Learn article on Medium/Substack",
        "Publish the final article publicly and start promoting it",
        """Finalize and publish the article from Task 4.

Before publishing checklist:
- Minimum 1,500 words
- At least 3 real statistics with sources cited
- 1 diagram or image (architecture diagram, market chart, or photo)
- Clear section headers
- Ends with a preview of your AEGIS project

After publishing:
- Share on LinkedIn with a 3-sentence post about what you learned
- Share in your TKS cohort group
- Post in 1-2 relevant Reddit communities (r/drones, r/MachineLearning, r/DefenseTech)
- Save the article URL in the metrics tracker

Target: 200+ views before Showcase day.
Track views weekly and update the "Article Views" metric in FOCUS OS.""",
        "medium.com | substack.com",
        "Published article URL + screenshot of publication",
    ),
    (
        2, 5,
        "Download and explore Drone-vs-Bird dataset",
        "Acquire the primary training dataset and understand its structure",
        """Download the Drone-vs-Bird Detection Challenge dataset (IEEE AVSS 2020).
~77,000 annotated video frames, drones vs birds in various conditions.

Alternative datasets if unavailable:
- DUT Anti-UAV dataset (Dalian University of Technology)
- Det-Fly dataset
- Search Roboflow Universe for "drone detection" — filter by >1000 images

After downloading:
1. Explore class distribution (how many drone vs bird frames?)
2. Visualize 20 random samples with annotations
3. Check image resolution and annotation format
4. Note any data quality issues (blurry images, wrong labels)

Document findings in /reports/dataset_analysis.md
Convert to YOLOv8 format if not already (use Roboflow or manual conversion)""",
        "roboflow.com/universe | paperswithcode.com/dataset/drone-vs-bird",
        "Dataset downloaded, converted to YOLOv8 format, analysis doc written",
    ),
    (
        2, 5,
        "Annotate 500 custom frames in Roboflow",
        "Create custom annotations for edge cases not in the main dataset",
        """Use Roboflow (roboflow.com) to annotate custom data covering gaps in the main dataset.

Focus on these edge cases:
- Drones at very long range (small objects, < 20px)
- Drones in cluttered backgrounds (trees, buildings, wires)
- Multiple drones in same frame
- Drones partially occluded
- Drones at night or low light (if dataset has this gap)

Annotation steps:
1. Create free Roboflow account and new project
2. Upload 500 frames from video (use a drone YouTube video as source)
3. Draw bounding boxes, assign correct class labels
4. Apply augmentations: flip, brightness +/-15%, blur, noise
5. Export in YOLOv8 format
6. Merge with main dataset

Target: at least 3 classes represented (drone, bird, background negatives)""",
        "roboflow.com | docs.roboflow.com/annotate",
        "Roboflow dataset link + 500 annotated images exported",
    ),
    (
        2, 6,
        "Train YOLOv8m model on drone dataset",
        "Train the primary object detector — target mAP@0.5 > 75%",
        """Training script location: /src/train_detector.py

Config:
- Model: YOLOv8m (medium — balance of speed and accuracy)
- Epochs: 100 (use early stopping with patience=15)
- Image size: 640
- Batch size: 16 (reduce to 8 if out of memory)
- Optimizer: AdamW
- Data augmentation: mosaic=1.0, mixup=0.1, flipud=0.0, fliplr=0.5

```python
from ultralytics import YOLO
model = YOLO('yolov8m.pt')
model.train(data='data/drone_dataset.yaml', epochs=100, imgsz=640, batch=16,
            project='runs/detect', name='aegis_v1')
```

After training:
- Check validation mAP@0.5 — target > 75%
- If < 60%: check dataset quality, increase epochs, try YOLOv8l
- If > 75%: move on
- Save best.pt to /models/detector_v1.pt

Log all experiments to WandB: wandb.init(project="aegis-cuas")""",
        "docs.ultralytics.com/modes/train | wandb.ai",
        "Trained model weights at /models/detector_v1.pt, mAP@0.5 logged",
    ),
    (
        2, 6,
        "Log training metrics to WandB",
        "Track all experiments systematically for comparison and Showcase",
        """Set up WandB logging for all training runs.

In training script add:
```python
import wandb
wandb.init(project="aegis-cuas", name="detector_v1", config={
    "model": "yolov8m",
    "epochs": 100,
    "batch": 16,
    "dataset": "drone_vs_bird_v1"
})
```

Log after training:
- mAP@0.5 and mAP@0.5:0.95
- Precision and Recall curves
- Confusion matrix
- Training loss curves (box_loss, cls_loss, dfl_loss)
- Inference speed (ms/frame)
- Sample predictions on 10 validation images

Update FOCUS OS metric: "YOLOv8 mAP@0.5" with your achieved value.
Save WandB run URL in /reports/experiment_log.md""",
        "wandb.ai | docs.ultralytics.com/integrations/wandb",
        "WandB run URL with all metrics logged, FOCUS OS metric updated",
    ),
    (
        2, 7,
        "Integrate ByteTrack multi-object tracker",
        "Add persistent drone identity tracking across video frames",
        """Integrate ByteTrack (preferred over DeepSORT — faster, more accurate)
with the trained YOLOv8 detector.

Install: pip install supervision (includes ByteTrack)

Implementation in /src/tracker.py:
```python
import supervision as sv
from ultralytics import YOLO

model = YOLO('/models/detector_v1.pt')
tracker = sv.ByteTracker()
annotator = sv.BoxAnnotator()

def process_video(video_path: str, output_path: str):
    cap = cv2.VideoCapture(video_path)
    while True:
        ret, frame = cap.read()
        if not ret: break
        result = model(frame)[0]
        detections = sv.Detections.from_ultralytics(result)
        detections = tracker.update_with_detections(detections)
        labels = [f"ID:{tid} {conf:.2f}" for tid, conf in
                  zip(detections.tracker_id, detections.confidence)]
        frame = annotator.annotate(frame, detections, labels)
```

Test on a 30-second drone video.
Verify: same drone keeps same ID across all frames (no ID switches).""",
        "supervision.roboflow.com/trackers | github.com/ifzhang/ByteTrack",
        "Demo video with stable drone IDs, /src/tracker.py complete",
    ),
    (
        2, 7,
        "Record Replicate 1 demo video",
        "Create a screen recording showing the detector + tracker working",
        """Record a 1-2 minute demo video showing:
1. Raw input video playing (drone footage)
2. AEGIS running in real-time: bounding boxes appearing around drones
3. Tracker IDs staying stable (same number on same drone across frames)
4. Terminal showing FPS and detection stats

Narrate or add text overlays explaining:
- What the model detects
- How tracking maintains identity
- Key metrics achieved (mAP, FPS)

Tools for recording: OBS Studio (free), or just screen record
Add simple text overlay with: model name, mAP score, FPS

Save to /demo/replicate1_demo.mp4
Share in TKS cohort for feedback.""",
        "obsproject.com",
        "/demo/replicate1_demo.mp4 — shareable and watchable",
    ),
    (
        3, 8,
        "Design threat classifier architecture",
        "Define the 5-class threat classification system and feature set",
        """Design the classifier that goes beyond detection — assessing WHAT TYPE of threat it is.

The 5 threat classes:
- HOSTILE_DRONE 🔴: fast, heading toward perimeter, erratic path
- RECON_DRONE 🟠: slow, hovering, circling an area
- FRIENDLY_DRONE 🟢: stable, predictable, pre-authorized
- BIRD ⚪: organic flight, flapping pattern, random direction
- AIRCRAFT ⚪: high altitude, fixed-wing, constant speed

Feature set (12 features per tracked object):
Visual (4): bbox_width, bbox_height, aspect_ratio, bbox_area
Motion (5): speed_px_per_frame, acceleration, heading_degrees, heading_change_rate, distance_to_center
Temporal (3): frames_tracked, hover_time_ratio, loiter_detected (bool)

Build feature extractor in /src/feature_extractor.py that takes
a track history (last 20 frames of bbox positions) and returns a 12-dim feature vector.

Write /reports/classifier_design.md documenting the architecture decision.""",
        "Your literature notes from Task 2",
        "/src/feature_extractor.py + /reports/classifier_design.md",
    ),
    (
        3, 8,
        "Extract trajectory features from tracked objects",
        "Build and test the feature extraction pipeline on real tracking data",
        """Run the tracker from Task 10 on 10 different videos and extract features for every tracked object.

In /src/feature_extractor.py implement:
```python
def extract_features(track_history: list[tuple]) -> np.ndarray:
    # track_history: list of (x_center, y_center, width, height) per frame
    positions = np.array([(x, y) for x, y, w, h in track_history])
    velocities = np.diff(positions, axis=0)
    speeds = np.linalg.norm(velocities, axis=1)

    features = [
        np.mean(speeds),      # avg speed
        np.std(speeds),       # acceleration proxy
        np.mean(widths),      # avg bbox width
        np.mean(heights),     # avg bbox height
        # ... all 12 features
    ]
    return np.array(features)
```

Label extracted feature vectors manually.
Create dataset: /data/classifier_features.csv with columns: feat1...feat12, label

Visualize feature distributions per class using matplotlib.
Target: at least 200 labeled samples across 5 classes.""",
        "numpy docs | pandas docs",
        "/data/classifier_features.csv + feature distribution plots",
    ),
    (
        3, 9,
        "Train threat classifier MLP",
        "Train the neural classifier — target accuracy > 85%",
        """Build and train the classifier in /src/threat_classifier.py

Architecture:
```python
import torch.nn as nn
class ThreatClassifier(nn.Module):
    def __init__(self, input_dim=12, num_classes=5):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, num_classes)
        )
```

Training config:
- Loss: CrossEntropyLoss (with class weights if imbalanced)
- Optimizer: Adam lr=1e-3
- Epochs: 200
- Train/val/test split: 70/15/15
- Use sklearn StandardScaler on features before training

If accuracy < 85%:
- Check class balance (oversample with SMOTE)
- Add more training samples
- Try RandomForest as baseline

Save model to /models/threat_classifier_v1.pt
Update FOCUS OS metric: "Threat Classification Accuracy" """,
        "pytorch.org | imbalanced-learn (SMOTE)",
        "/models/threat_classifier_v1.pt, accuracy > 85% achieved",
    ),
    (
        3, 9,
        "Generate confusion matrix and write analysis",
        "Evaluate classifier in detail and document findings",
        """Generate full evaluation report for the threat classifier.

Compute and save:
1. Confusion matrix (5x5) — use seaborn heatmap, save as /reports/confusion_matrix.png
2. Per-class metrics: precision, recall, F1-score for each of 5 threat classes
3. Most common misclassifications

```python
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns
```

Write /reports/classifier_analysis.md with:
- Overall accuracy
- Which classes are hardest to distinguish and WHY
- What additional features could improve accuracy
- Whether errors are dangerous (HOSTILE classified as FRIENDLY = critical)

Integrate classifier with tracker: every tracked object gets a threat class label
visible on the bounding box in video output.""",
        "scikit-learn.org/metrics | seaborn docs",
        "/reports/confusion_matrix.png + /reports/classifier_analysis.md",
    ),
    (
        4, 10,
        "Build LSTM trajectory predictor",
        "Predict where a hostile drone will be 5 seconds into the future",
        """Build in /src/trajectory_predictor.py

Architecture:
```python
class TrajectoryLSTM(nn.Module):
    def __init__(self, input_dim=4, hidden_dim=64, output_dim=4, seq_len=20):
        # input: sequence of (x, y, vx, vy) for last 20 frames
        # output: predicted (x, y, vx, vy) for next 10 frames
        self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers=2,
                            batch_first=True, dropout=0.2)
        self.fc = nn.Linear(hidden_dim, output_dim * 10)
```

Training data: extract sequences from tracker outputs (sliding window of 20 → next 10 frames)

Evaluation metrics:
- ADE (Average Displacement Error): avg pixel error across all predicted frames
- FDE (Final Displacement Error): pixel error at the final predicted frame
- Target: ADE < 1.5 meters equivalent

Visualize: draw dotted line showing predicted path on top of actual path.
Update FOCUS OS metric: "LSTM ADE" """,
        "Social LSTM paper | pytorch.org/tutorials/intermediate/seq2seq_translation_tutorial",
        "/src/trajectory_predictor.py + ADE metric logged",
    ),
    (
        4, 11,
        "Build threat fusion engine",
        "Combine all signals into a unified 0-10 threat score",
        """Build in /src/threat_fusion.py

```python
def compute_threat_score(
    classifier_confidence: float,  # 0-1
    classifier_class: str,         # threat class label
    trajectory_anomaly: float,     # 0-1, how unusual is the path?
    approach_velocity: float,      # px/frame toward protected zone
    loiter_duration: int           # frames spent hovering
) -> float:                        # returns 0.0 to 10.0
```

Weights by class:
- HOSTILE_DRONE:  score = 3.5*conf + 2.5*anomaly + 2.5*approach + 1.5*loiter
- RECON_DRONE:    score = 2.0*conf + 1.5*anomaly + 1.0*approach + 3.0*loiter
- BIRD:           score = max(score, 1.0)  — cap at low threat
- FRIENDLY_DRONE: score = 0.0  — override to zero
- AIRCRAFT:       score = 0.5  — minimal background threat

Alert thresholds:
- score >= 8.0: 🔴 CRITICAL
- score >= 5.0: 🟠 WARNING
- score >= 2.0: 🟡 NOTICE
- score < 2.0:  ⚪ CLEAR

Write unit tests in /tests/test_fusion.py with 10 test scenarios.""",
        "Your scope.md threat class definitions",
        "/src/threat_fusion.py + /tests/test_fusion.py all passing",
    ),
    (
        4, 12,
        "Build AEGIS Streamlit dashboard",
        "The main visual interface — real-time video + threat panel + alert log",
        """Build in /demo/aegis_dashboard.py (separate from FOCUS OS app)

Layout (layout='wide'):
Left column (60%): Live video feed
  - Bounding boxes colored by threat level (red/orange/yellow/green/white)
  - Tracker ID label on each box
  - Dotted trajectory prediction line for HOSTILE/RECON drones
  - Geofence circle on frame

Right column (40%):
  Top: 3 metrics — Active Threats (red), Under Watch (orange), All Clear (green)
  Middle: Live threat table:
    | Track ID | Class | Threat Score | Trend | Action |
    | 7 | HOSTILE_DRONE | 8.4 🔴 | ↑ | ALERT |
  Bottom: Alert log (last 10 alerts with timestamp, class, score, reason)
  Example: "14:23:07 — Track#7 HOSTILE_DRONE 8.4 | high approach velocity + erratic path"

Add explainability to each alert — show WHICH features triggered it.
Add a "Run on video file" button: user uploads .mp4 and pipeline runs on it.""",
        "streamlit.io/docs | supervision.roboflow.com",
        "/demo/aegis_dashboard.py — fully functional, runnable with streamlit run",
    ),
    (
        4, 13,
        "Full pipeline integration test",
        "Connect all components end-to-end and validate the complete AEGIS system",
        """Integration test: video → detector → tracker → features → classifier → LSTM → fusion → dashboard

Test on 5 scenarios:
1. Single drone approaching head-on → should trigger CRITICAL
2. Bird flying across frame → should stay CLEAR or NOTICE
3. Multiple drones, one hostile one friendly → should differentiate
4. Recon drone circling → should trigger WARNING after 5-10s of loitering
5. Empty sky with aircraft → should show CLEAR

For each scenario log:
- Correct classification? (Y/N)
- Time from drone entering frame to first alert (latency in seconds)
- Average FPS during processing
- Any ID switches or missed detections

Write /reports/integration_test_results.md with all 5 scenario results.
Fix any pipeline bugs found.""",
        "Your test videos from Phase 2/3",
        "/reports/integration_test_results.md — all 5 scenarios documented",
    ),
    (
        5, 14,
        "Record final demo video",
        "Create the 3-5 minute narrated showcase demo",
        """Record a professional demo video of AEGIS running end-to-end.

Video structure:
0:00–0:30: Hook — show a real news headline about drone threat, then cut to AEGIS dashboard
0:30–1:30: Show the pipeline — explain each component in 1 sentence while it runs
1:30–3:00: Live demo — run 2 scenarios:
  Scenario A: hostile drone approaches, AEGIS triggers CRITICAL alert
  Scenario B: bird flies through, AEGIS correctly ignores it
3:00–3:30: Metrics slide — mAP, accuracy, FPS, ADE
3:30–4:00: Impact statement + what's next (multi-camera, edge deployment, RF sensor fusion)

Recording tips:
- Use OBS Studio, record at 1080p
- Add your voice narration
- Add simple title cards between sections
- Background music: low volume, no copyright (YouTube Audio Library)

Save final video to /demo/aegis_showcase_demo.mp4
Upload to YouTube (unlisted) and save link.""",
        "obsproject.com | YouTube Audio Library",
        "/demo/aegis_showcase_demo.mp4 + YouTube link",
    ),
    (
        5, 15,
        "Generate and rehearse Showcase pitch",
        "Write and practice the 90-second verbal pitch for TKS Showcase",
        """Use FOCUS OS 'Generate Showcase Pitch' button to get a draft, then customize.

Pitch structure (90 seconds = ~225 words):
HOOK (10s): "Last year, a drone shut down Gatwick Airport for 36 hours, stranding 140,000 passengers."
PROBLEM (15s): "Existing C-UAS systems cost $500K–$2M and require specialized radar infrastructure."
SOLUTION (20s): "AEGIS is a software-first AI system that runs on standard security cameras — no radar needed."
DEMO TEASE (20s): "In my demo you'll see AEGIS detect, classify, and predict the trajectory of a hostile drone in real-time — with every alert explained."
METRICS (15s): "YOLOv8 detector at X% mAP, threat classifier at Y% accuracy, running at Z FPS."
IMPACT (10s): "This makes counter-drone protection accessible to airports, stadiums, and critical infrastructure worldwide."

Practice checklist:
- [ ] Rehearse 5 times alone
- [ ] Record yourself and watch it back
- [ ] Practice answering: "How is this different from Anduril?"
- [ ] Practice answering: "What's your accuracy on real-world data?"
- [ ] Practice answering: "What are the ethical implications?"

Finalize and publish the technical article on Medium.""",
        "Your metrics from FOCUS OS dashboard",
        "Pitch memorized + article published + all FOCUS OS metrics updated",
    ),
    (
        5, 15,
        "Publish final technical article",
        "Publish a detailed Medium post on building AEGIS end-to-end",
        """Write and publish the definitive technical article on building AEGIS.

Article title: "How I Built an AI Counter-Drone System in 15 Weeks"

Sections:
1. The problem and why I chose it
2. The tech stack (YOLO + ByteTrack + MLP + LSTM + Streamlit)
3. Key results with actual numbers (mAP, accuracy, FPS, ADE)
4. What I'd do differently
5. What's next for AEGIS

Include:
- Architecture diagram (draw in Excalidraw or Figma)
- Screenshots from AEGIS dashboard
- Code snippets for the most interesting parts
- Link to GitHub repo

Minimum 2,000 words. Publish on Medium or Substack.
Share the same way as Task 5: LinkedIn, TKS cohort, Reddit.
Update "Article Views" metric as views come in.""",
        "medium.com | Your FOCUS OS daily logs for content",
        "Published article URL with 200+ views target",
    ),
]

SEED_METRICS = [
    ("YOLOv8 mAP@0.5", 75.0, 0.0, "%"),
    ("Threat Classification Accuracy", 85.0, 0.0, "%"),
    ("Inference Speed", 50.0, 0.0, "ms/frame"),
    ("Article Views", 200.0, 0.0, "views"),
    ("LSTM ADE", 1.5, 0.0, "meters"),
]

PHASE_NAMES = {
    0: "Phase 0 — Foundation",
    1: "Phase 1 — Learn",
    2: "Phase 2 — Replicate 1 (Detector)",
    3: "Phase 3 — Replicate 2 (Classifier)",
    4: "Phase 4 — Create (AEGIS)",
    5: "Phase 5 — Showcase",
}


def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def _rows(cursor_result):
    return [dict(row) for row in cursor_result]


def init_db():
    with _conn() as con:
        cur = con.cursor()
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phase INTEGER NOT NULL,
                week INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                details TEXT,
                resources TEXT,
                expected_output TEXT,
                status TEXT DEFAULT 'pending',
                created_at TEXT DEFAULT (datetime('now')),
                completed_at TEXT
            );
            CREATE TABLE IF NOT EXISTS daily_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                yesterday TEXT,
                today TEXT,
                blockers TEXT,
                created_at TEXT DEFAULT (datetime('now'))
            );
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                target REAL NOT NULL,
                current_value REAL DEFAULT 0,
                unit TEXT,
                updated_at TEXT DEFAULT (datetime('now'))
            );
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TEXT DEFAULT (datetime('now'))
            );
        """)

        # Add new columns to existing tasks table if upgrading from old schema
        for col, typedef in [
            ("details", "TEXT"),
            ("resources", "TEXT"),
            ("expected_output", "TEXT"),
        ]:
            try:
                cur.execute(f"ALTER TABLE tasks ADD COLUMN {col} {typedef}")
            except Exception:
                pass  # column already exists

        # Seed only on first run
        count = cur.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        if count == 0:
            cur.executemany(
                """INSERT INTO tasks (phase, week, title, description, details, resources, expected_output)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                SEED_TASKS,
            )
        count = cur.execute("SELECT COUNT(*) FROM metrics").fetchone()[0]
        if count == 0:
            cur.executemany(
                "INSERT INTO metrics (name, target, current_value, unit) VALUES (?, ?, ?, ?)",
                SEED_METRICS,
            )
        con.commit()


def get_tasks(phase=None, status=None):
    with _conn() as con:
        query = "SELECT * FROM tasks WHERE 1=1"
        params = []
        if phase is not None:
            query += " AND phase = ?"
            params.append(phase)
        if status is not None:
            query += " AND status = ?"
            params.append(status)
        query += " ORDER BY phase, week, id"
        return _rows(con.execute(query, params).fetchall())


def get_all_tasks():
    with _conn() as con:
        return _rows(con.execute("SELECT * FROM tasks ORDER BY phase, week, id").fetchall())


def complete_task(task_id):
    with _conn() as con:
        con.execute(
            "UPDATE tasks SET status='done', completed_at=datetime('now') WHERE id=?",
            (task_id,),
        )
        con.commit()


def uncomplete_task(task_id):
    with _conn() as con:
        con.execute(
            "UPDATE tasks SET status='pending', completed_at=NULL WHERE id=?",
            (task_id,),
        )
        con.commit()


def add_log(yesterday, today, blockers):
    with _conn() as con:
        con.execute(
            "INSERT INTO daily_logs (date, yesterday, today, blockers) VALUES (date('now'), ?, ?, ?)",
            (yesterday, today, blockers),
        )
        con.commit()


def update_metric(metric_id, new_value):
    with _conn() as con:
        con.execute(
            "UPDATE metrics SET current_value=?, updated_at=datetime('now') WHERE id=?",
            (new_value, metric_id),
        )
        con.commit()


def get_all_metrics():
    with _conn() as con:
        return _rows(con.execute("SELECT * FROM metrics ORDER BY id").fetchall())


def get_chat_history(limit=10):
    with _conn() as con:
        rows = _rows(con.execute(
            "SELECT role, content FROM chat_history ORDER BY timestamp DESC LIMIT ?",
            (limit,),
        ).fetchall())
        return list(reversed(rows))


def save_message(role, content):
    with _conn() as con:
        con.execute(
            "INSERT INTO chat_history (role, content) VALUES (?, ?)",
            (role, content),
        )
        con.commit()


def get_recent_logs(days=7):
    with _conn() as con:
        cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        return _rows(con.execute(
            "SELECT * FROM daily_logs WHERE date >= ? ORDER BY date DESC",
            (cutoff,),
        ).fetchall())


def get_all_logs():
    with _conn() as con:
        return _rows(con.execute("SELECT * FROM daily_logs ORDER BY date DESC").fetchall())


def get_current_week():
    with _conn() as con:
        row = con.execute(
            "SELECT week FROM tasks WHERE status='pending' ORDER BY phase, week, id LIMIT 1"
        ).fetchone()
    if row:
        return max(1, row["week"])
    return 15


def get_current_phase():
    with _conn() as con:
        row = con.execute(
            "SELECT phase FROM tasks WHERE status='pending' GROUP BY phase ORDER BY phase ASC LIMIT 1"
        ).fetchone()
    if row:
        return row["phase"]
    return 5


def get_active_streak():
    with _conn() as con:
        rows = _rows(con.execute(
            "SELECT DISTINCT date FROM daily_logs ORDER BY date DESC"
        ).fetchall())
    if not rows:
        return 0
    streak = 0
    check = datetime.now().date()
    for row in rows:
        log_date = datetime.strptime(row["date"], "%Y-%m-%d").date()
        if log_date == check or log_date == check - timedelta(days=1):
            streak += 1
            check = log_date - timedelta(days=1)
        else:
            break
    return streak
