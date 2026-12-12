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
  departmentName: string;
  presentationDate: string;
}

export const presentationConfig: PresentationConfig = {
  projectTitle: "CLASSICAL COMPUTER VISION-BASED VIDEO STABILIZATION",
  projectSubtitle: "Feature Tracking, Motion Estimation and Trajectory Smoothing",
  student1Name: "[Student Name Surname]",
  student2Name: "[Student Name Surname]",
  courseCode: "[Course Code]",
  courseName: "[Course Name]",
  universityName: "[University Name]",
  departmentName: "[Department Name]",
  presentationDate: "December 2026",
};
