"""Verify small-person misses using original-coordinate detector predictions."""

CONFIDENCE = 0.30
MATCH_IOU = 0.50
NMS_IOU = 0.70
IMAGE_SIZE = 640


def box_iou(a, b):
    """IoU for two xyxy boxes in original image coordinates."""
    left, top = max(a[0], b[0]), max(a[1], b[1])
    right, bottom = min(a[2], b[2]), min(a[3], b[3])
    intersection = max(0, right-left) * max(0, bottom-top)
    union = ((a[2]-a[0]) * (a[3]-a[1])
             + (b[2]-b[0]) * (b[3]-b[1]) - intersection)
    return intersection / union if union > 0 else 0.0


def is_small_person(annotation):
    """Keep the group's original size criterion; ignore crowd regions."""
    return (annotation['category_id'] == 1
            and not annotation.get('iscrowd', 0)
            and 0 < annotation['bbox'][3] < 20
            and 0 < annotation['area'] < 1024)


def predict_people(model, image_path):
    result = model.predict(
        str(image_path), classes=[0], conf=CONFIDENCE,
        iou=NMS_IOU, imgsz=IMAGE_SIZE, rect=False,
        device='cpu', augment=False, max_det=300,
        verbose=False,
    )[0]
    return [dict(xyxy=box.xyxy[0].tolist(), confidence=float(box.conf[0]))
            for box in result.boxes]


def verify_people(annotations, predictions):
    """Confidence-ordered, one-to-one matches against all noncrowd person GT.

    A detection can match one GT at most. Match all person sizes first,
    then identify unmatched small GT; an image is positive if any remain.
    NMS IoU controls detector suppression; MATCH_IOU controls GT matching.
    """
    people = [a for a in annotations
              if a['category_id'] == 1 and not a.get('iscrowd', 0)]
    matched = {}
    for pred_index, prediction in sorted(
            enumerate(predictions), key=lambda pair: -pair[1]['confidence']):
        if prediction['confidence'] < CONFIDENCE:
            continue
        candidates = []
        for annotation in people:
            if annotation['id'] in matched:
                continue
            x, y, width, height = annotation['bbox']
            overlap = box_iou([x, y, x+width, y+height], prediction['xyxy'])
            if overlap >= MATCH_IOU:
                candidates.append((overlap, annotation['id']))
        if candidates:
            overlap, annotation_id = max(candidates)
            matched[annotation_id] = dict(prediction_index=pred_index, iou=overlap)
    small_ids = [a['id'] for a in people if is_small_person(a)]
    missed_ids = [annotation_id for annotation_id in small_ids
                  if annotation_id not in matched]
    return dict(verified=bool(missed_ids), small_ids=small_ids,
                missed_ids=missed_ids, matched=matched)
