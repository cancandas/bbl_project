/**
 * Centralized Academic Presentation Configuration
 * ------------------------------------------------
 * Edit student names, course details, university, and presentation date here.
 * Changes automatically propagate to the cover slide and presentation header.
 */
export interface PresentationConfig {
  projectTitle: string;
  projectSubtitle: string;
  student1Name: string;
  student2Name: string;
  courseCode: string;
  courseName: string;
  universityName: string;
  presentationDate: string;
}

export const presentationConfig: PresentationConfig = {
  projectTitle: "CLASSICAL COMPUTER VISION-BASED VIDEO STABILIZATION",
  projectSubtitle: "Feature Tracking, Motion Estimation and Trajectory Smoothing",
  student1Name: "Can Candaş",
  student2Name: "Fatihcan Uslu",
  courseCode: "BBL 588E",
  courseName: "Advanced Topics in Image Analysis",
  universityName: "Istanbul Technical University",
  presentationDate: "December 2026",
};
