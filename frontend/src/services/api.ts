/**
 * API service for blog endpoints
 */

import type { Post, Comment, CreateCommentRequest, CreatePostRequest } from '../types/blog';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

/**
 * Fetch all posts
 */
export const fetchPosts = async (): Promise<Post[]> => {
  const response = await fetch(`${API_BASE_URL}/blog/posts/`);
  if (!response.ok) {
    throw new Error('Failed to fetch posts');
  }
  return response.json();
};

/**
 * Fetch a single post with comments
 */
export const fetchPost = async (id: number): Promise<Post> => {
  const response = await fetch(`${API_BASE_URL}/blog/posts/${id}/`);
  if (!response.ok) {
    throw new Error('Failed to fetch post');
  }
  return response.json();
};

/**
 * Create a new comment
 */
export const createComment = async (data: CreateCommentRequest): Promise<Comment> => {
  const response = await fetch(`${API_BASE_URL}/blog/comments/create/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data),
  });
  
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to create comment');
  }
  
  return response.json();
};

/**
 * Create a new post
 */
export const createPost = async (data: CreatePostRequest): Promise<Post> => {
  const response = await fetch(`${API_BASE_URL}/blog/posts/create/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data),
  });
  
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to create post');
  }
  
  return response.json();
};

/**
 * Fetch all comments with optional filters
 */
export const fetchComments = async (params?: {
  flagged?: boolean;
  post_id?: number;
}): Promise<Comment[]> => {
  const queryParams = new URLSearchParams();
  if (params?.flagged !== undefined) {
    queryParams.append('flagged', params.flagged.toString());
  }
  if (params?.post_id !== undefined) {
    queryParams.append('post_id', params.post_id.toString());
  }
  
  const url = `${API_BASE_URL}/blog/comments/${queryParams.toString() ? `?${queryParams.toString()}` : ''}`;
  const response = await fetch(url);
  
  if (!response.ok) {
    throw new Error('Failed to fetch comments');
  }
  
  return response.json();
};
