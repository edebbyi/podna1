from supabase import create_client, Client
from typing import Optional
import os
from datetime import datetime, timedelta
import mimetypes

class SupabaseStorageService:
    def __init__(self, url: str, key: str):
        self.client: Client = create_client(url, key)
        self.bucket_name = "podna-images"
        
        # Ensure bucket exists
        try:
            self.client.storage.get_bucket(self.bucket_name)
        except:
            # Create bucket if it doesn't exist
            try:
                self.client.storage.create_bucket(
                    self.bucket_name,
                    options={"public": True}
                )
            except Exception as e:
                print(f"Bucket creation error (may already exist): {e}")
    
    async def upload_image(
        self, 
        image_data: bytes, 
        filename: str, 
        user_id: str,
        folder: str = "uploads"
    ) -> str:
        """
        Upload image to Supabase Storage
        
        Args:
            image_data: Image bytes
            filename: Original filename
            user_id: User ID for organization
            folder: Folder path (uploads, generations, etc.)
            
        Returns:
            Public URL of uploaded image
        """
        try:
            # Create unique path
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_path = f"{folder}/{user_id}/{timestamp}_{filename}"
            
            # Detect mime type
            mime_type = mimetypes.guess_type(filename)[0] or "image/jpeg"
            
            # Upload to Supabase
            self.client.storage.from_(self.bucket_name).upload(
                path=file_path,
                file=image_data,
                file_options={
                    "content-type": mime_type,
                    "cache-control": "3600",
                    "upsert": "false"
                }
            )
            
            # Get public URL
            url = self.client.storage.from_(self.bucket_name).get_public_url(file_path)
            
            return url
            
        except Exception as e:
            print(f"Error uploading image: {e}")
            raise
    
    async def download_image(self, file_path: str) -> bytes:
        """
        Download image from Supabase Storage
        
        Args:
            file_path: Path in storage bucket
            
        Returns:
            Image bytes
        """
        try:
            response = self.client.storage.from_(self.bucket_name).download(file_path)
            return response
            
        except Exception as e:
            print(f"Error downloading image: {e}")
            raise
    
    async def delete_image(self, file_path: str) -> bool:
        """
        Delete image from Supabase Storage
        
        Args:
            file_path: Path in storage bucket
            
        Returns:
            True if successful
        """
        try:
            self.client.storage.from_(self.bucket_name).remove([file_path])
            return True
            
        except Exception as e:
            print(f"Error deleting image: {e}")
            return False
    
    async def generate_signed_url(
        self, 
        file_path: str, 
        expires_in: int = 3600
    ) -> str:
        """
        Generate signed URL for private access
        
        Args:
            file_path: Path in storage bucket
            expires_in: Expiration time in seconds
            
        Returns:
            Signed URL
        """
        try:
            response = self.client.storage.from_(self.bucket_name).create_signed_url(
                file_path, 
                expires_in
            )
            return response['signedURL']
            
        except Exception as e:
            print(f"Error generating signed URL: {e}")
            raise
    
    async def list_user_images(
        self, 
        user_id: str, 
        folder: str = "uploads",
        limit: int = 100
    ) -> list:
        """
        List all images for a user
        
        Args:
            user_id: User ID
            folder: Folder path
            limit: Maximum number of results
            
        Returns:
            List of file objects
        """
        try:
            path = f"{folder}/{user_id}"
            files = self.client.storage.from_(self.bucket_name).list(
                path=path,
                options={"limit": limit, "sortBy": {"column": "created_at", "order": "desc"}}
            )
            return files
            
        except Exception as e:
            print(f"Error listing images: {e}")
            return []

# Global instance
_storage_service = None

def get_storage_service(url: str = None, key: str = None) -> SupabaseStorageService:
    """Get or create SupabaseStorageService instance"""
    global _storage_service
    if _storage_service is None:
        if url is None:
            url = os.getenv("SUPABASE_URL")
        if key is None:
            key = os.getenv("SUPABASE_KEY")
        _storage_service = SupabaseStorageService(url, key)
    return _storage_service
