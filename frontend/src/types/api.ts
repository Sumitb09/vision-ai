export interface User { id: number; name: string; email: string; }
export interface AuthResponse { success: boolean; access_token: string; token_type: string; user: User; }
export interface RegistrationResponse { success: boolean; user_id: number; message: string; }
export interface MultimodalResponse { request_id: string; processing_time: number; provider: string; tokens_used: number; confidence: number; structured_output: Record<string, unknown>; cached: boolean; status: string; }
export interface ApiError { detail?: string; message?: string; }
export interface Activity { id: string; type: string; title: string; timestamp: string; }
