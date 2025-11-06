using UnityEngine;
using CesiumForUnity;

public class MapManager : MonoBehaviour
{
    [Header("Cesium Components")]
    public CesiumGeoreference georeference;
    public CesiumCameraController cameraController;
    public Camera mainCamera;
    
    [Header("Map Settings")]
    public float flyToSpeed = 2.0f;
    public float defaultAltitude = 1000.0f;
    public float revealAltitude = 200.0f;
    
    [Header("Current Target")]
    public double targetLatitude;
    public double targetLongitude;
    
    private bool isFlying = false;
    private bool revealActive = false;
    
    public void Initialize()
    {
        // Set up the georeference if not already configured
        if (georeference == null)
        {
            georeference = FindObjectOfType<CesiumGeoreference>();
        }
        
        if (cameraController == null)
        {
            cameraController = FindObjectOfType<CesiumCameraController>();
        }
        
        if (mainCamera == null)
        {
            mainCamera = Camera.main;
        }
        
        // Start at a global view
        SetGlobalView();
    }
    
    public void SetGlobalView()
    {
        // Position camera for global view
        if (georeference != null)
        {
            // Set to a high altitude view of Earth
            georeference.SetOriginLongitudeLatitudeHeight(0.0, 0.0, 20000000.0);
        }
    }
    
    public void StartRevealSequence(float latitude, float longitude)
    {
        targetLatitude = latitude;
        targetLongitude = longitude;
        revealActive = true;
        
        // Start the dramatic fly-to sequence
        FlyToTarget();
    }
    
    private void FlyToTarget()
    {
        if (isFlying) return;
        
        isFlying = true;
        
        // Use Cesium's fly-to functionality
        if (cameraController != null)
        {
            // Create a smooth flight to the target coordinates
            StartCoroutine(SmoothFlyTo(targetLatitude, targetLongitude, revealAltitude));
        }
    }
    
    private System.Collections.IEnumerator SmoothFlyTo(double lat, double lon, float altitude)
    {
        // Calculate the flight duration based on distance
        float flightDuration = flyToSpeed;
        
        // Get current position
        var currentOrigin = georeference.GetOriginLongitudeLatitudeHeight();
        
        // Interpolate to target position
        float elapsedTime = 0f;
        
        while (elapsedTime < flightDuration)
        {
            float t = elapsedTime / flightDuration;
            t = Mathf.SmoothStep(0f, 1f, t); // Smooth interpolation
            
            // Interpolate longitude, latitude, and height
            double currentLon = Mathf.Lerp((float)currentOrigin.x, (float)lon, t);
            double currentLat = Mathf.Lerp((float)currentOrigin.y, (float)lat, t);
            double currentHeight = Mathf.Lerp((float)currentOrigin.z, altitude, t);
            
            // Update georeference
            georeference.SetOriginLongitudeLatitudeHeight(currentLon, currentLat, currentHeight);
            
            elapsedTime += Time.deltaTime;
            yield return null;
        }
        
        // Ensure we end exactly at the target
        georeference.SetOriginLongitudeLatitudeHeight(lon, lat, altitude);
        
        isFlying = false;
        
        // Notify that the reveal is complete
        OnRevealComplete();
    }
    
    private void OnRevealComplete()
    {
        // Enable camera controls for player exploration
        if (cameraController != null)
        {
            cameraController.enabled = true;
        }
        
        // Show the target photo overlay
        ShowTargetPhotoOverlay();
        
        // Notify the game manager that reveal is complete
        GameManager.Instance.uiManager.ShowInstructions("Explore the area and compare with your impressions!");
    }
    
    private void ShowTargetPhotoOverlay()
    {
        // This will overlay the actual target photo on the 3D scene
        // Implementation depends on how you want to display the photo
        // Could be a UI overlay, or a 3D billboard in the scene
        
        // For now, just log that we would show the photo
        Debug.Log($"Showing target photo overlay at {targetLatitude}, {targetLongitude}");
    }
    
    public void ZoomIn()
    {
        if (georeference != null)
        {
            var currentPos = georeference.GetOriginLongitudeLatitudeHeight();
            double newHeight = currentPos.z * 0.5; // Zoom in by 50%
            newHeight = System.Math.Max(newHeight, 10.0); // Minimum height
            georeference.SetOriginLongitudeLatitudeHeight(currentPos.x, currentPos.y, newHeight);
        }
    }
    
    public void ZoomOut()
    {
        if (georeference != null)
        {
            var currentPos = georeference.GetOriginLongitudeLatitudeHeight();
            double newHeight = currentPos.z * 2.0; // Zoom out by 100%
            newHeight = System.Math.Min(newHeight, 50000000.0); // Maximum height
            georeference.SetOriginLongitudeLatitudeHeight(currentPos.x, currentPos.y, newHeight);
        }
    }
    
    public void ResetToGlobalView()
    {
        revealActive = false;
        SetGlobalView();
    }
    
    // Method to be called when questions are answered
    public void TriggerReveal(Target target)
    {
        StartRevealSequence(target.latitude, target.longitude);
    }
}

