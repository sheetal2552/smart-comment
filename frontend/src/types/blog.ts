/**
 * Type definitions for blog entities
 */

export interface Comment {
  id: number;
  text: string;
  author: string;
  post: number;
  created_at: string;
  flagged: boolean;
  classification_result: string;
  classification_confidence: number | null;
}

export interface Post {
  id: number;
  title: string;
  body: string;
  created_at: string;
  updated_at: string;
  comment_count: number;
  flagged_comment_count: number;
  comments?: Comment[];
}

export interface CreateCommentRequest {
  text: string;
  author: string;
  post: number;
}

export interface CreatePostRequest {
  title: string;
  body: string;
}
