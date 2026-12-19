/** Per-frame pose data. Mirrors src/ippt/common/keypoints.py. */
export const KP = {
  NOSE: 0, L_EYE: 1, R_EYE: 2, L_EAR: 3, R_EAR: 4,
  L_SHOULDER: 5, R_SHOULDER: 6, L_ELBOW: 7, R_ELBOW: 8, L_WRIST: 9, R_WRIST: 10,
  L_HIP: 11, R_HIP: 12, L_KNEE: 13, R_KNEE: 14, L_ANKLE: 15, R_ANKLE: 16,
} as const;

export interface Detection {
  box: number[]; // [x1, y1, x2, y2]
  keypoints: number[][]; // [17][x, y, confidence]
  score: number;
  trackId: number | null;
}

export interface Frame {
  tMs: number;
  detections: Detection[];
  width: number;
  height: number;
}

export function area(d: Detection): number {
  return Math.max(0, d.box[2] - d.box[0]) * Math.max(0, d.box[3] - d.box[1]);
}

/** Parse a frame as written by Frame.to_dict() in Python (snake_case). */
export function frameFromJson(f: any): Frame {
  return {
    tMs: f.t_ms,
    width: f.width,
    height: f.height,
    detections: f.detections.map((d: any) => ({
      box: d.box,
      keypoints: d.keypoints,
      score: d.score,
      trackId: d.track_id,
    })),
  };
}
