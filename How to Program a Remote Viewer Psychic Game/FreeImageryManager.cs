using UnityEngine;
using System.Collections;
using System.Collections.Generic;
using UnityEngine.Networking;
using System;
using Newtonsoft.Json;

public class FreeImageryManager : MonoBehaviour
{
    [Header("API Configuration")]
    public bool useNASAImagery = true;
    public bool useMapillaryImages = true;
    public string nasaAPIKey = "DEMO_KEY"; // Free demo key, get your own at api.nasa.gov
    
    [Header("Cache Settings")]
    public int maxCacheSize = 100;
    public float cacheExpiryHours = 24f;
    
    [Header("Image Settings")]
    public int nasaImageWidth = 512;
    public int nasaImageHeight = 512;
    public float nasaZoomLevel = 0.15f; // Zoom level for NASA imagery
    
    private Dictionary<string, CachedImage> imageCache;
    private Queue<string> cacheOrder;
    
    [System.Serializable]
    public class CachedImage
    {
        public Texture2D texture;
        public DateTime cacheTime;
        public string source;
    }
    
    [System.Serializable]
    public class NASAImageResponse
    {
        public string date;
        public string url;
        public string id;
    }
    
    [System.Serializable]
    public class MapillaryImageResponse
    {
        public MapillaryImage[] data;
    }
    
    [System.Serializable]
    public class MapillaryImage
    {
        public string id;
        public double[] geometry;
        public string thumb_1024_url;
        public string thumb_2048_url;
    }
    
    public class ImageryResult
    {
        public Texture2D nasaImage;
        public List<Texture2D> mapillaryImages;
        public string location;
        public float latitude;
        public float longitude;
        public bool success;
        public string error;
    }
    
    private void Start()
    {
        imageCache = new Dictionary<string, CachedImage>();
        cacheOrder = new Queue<string>();
    }
    
    public void GetLocationImagery(float latitude, float longitude, string locationName, 
        System.Action<ImageryResult> onComplete)
    {
        StartCoroutine(FetchLocationImagery(latitude, longitude, locationName, onComplete));
    }
    
    private IEnumerator FetchLocationImagery(float latitude, float longitude, string locationName,
        System.Action<ImageryResult> onComplete)
    {
        ImageryResult result = new ImageryResult
        {
            latitude = latitude,
            longitude = longitude,
            location = locationName,
            mapillaryImages = new List<Texture2D>()
        };
        
        // Fetch NASA satellite imagery
        if (useNASAImagery)
        {
            yield return StartCoroutine(FetchNASAImagery(latitude, longitude, (texture, error) =>
            {
                if (texture != null)
                {
                    result.nasaImage = texture;
                }
                else
                {
                    Debug.LogWarning($"NASA imagery failed: {error}");
                }
            }));
        }
        
        // Fetch Mapillary street-level images
        if (useMapillaryImages)
        {
            yield return StartCoroutine(FetchMapillaryImages(latitude, longitude, (images, error) =>
            {
                if (images != null && images.Count > 0)
                {
                    result.mapillaryImages = images;
                }
                else
                {
                    Debug.LogWarning($"Mapillary images failed: {error}");
                }
            }));
        }
        
        result.success = result.nasaImage != null || result.mapillaryImages.Count > 0;
        if (!result.success)
        {
            result.error = "Failed to fetch imagery from all sources";
        }
        
        onComplete?.Invoke(result);
    }
    
    private IEnumerator FetchNASAImagery(float latitude, float longitude, 
        System.Action<Texture2D, string> onComplete)
    {
        string cacheKey = $"nasa_{latitude:F4}_{longitude:F4}";
        
        // Check cache first
        if (imageCache.ContainsKey(cacheKey))
        {
            var cached = imageCache[cacheKey];
            if (DateTime.Now.Subtract(cached.cacheTime).TotalHours < cacheExpiryHours)
            {
                onComplete?.Invoke(cached.texture, null);
                yield break;
            }
        }
        
        // NASA Earth Imagery API
        string nasaUrl = $"https://api.nasa.gov/planetary/earth/imagery" +
                        $"?lon={longitude}&lat={latitude}" +
                        $"&dim={nasaImageWidth}x{nasaImageHeight}" +
                        $"&api_key={nasaAPIKey}";
        
        using (UnityWebRequest request = UnityWebRequestTexture.GetTexture(nasaUrl))
        {
            request.timeout = 15;
            yield return request.SendWebRequest();
            
            if (request.result == UnityWebRequest.Result.Success)
            {
                Texture2D texture = DownloadHandlerTexture.GetContent(request);
                CacheImage(cacheKey, texture, "NASA");
                onComplete?.Invoke(texture, null);
            }
            else
            {
                onComplete?.Invoke(null, request.error);
            }
        }
    }
    
    private IEnumerator FetchMapillaryImages(float latitude, float longitude,
        System.Action<List<Texture2D>, string> onComplete)
    {
        string cacheKey = $"mapillary_{latitude:F4}_{longitude:F4}";
        
        // Check cache first
        if (imageCache.ContainsKey(cacheKey))
        {
            var cached = imageCache[cacheKey];
            if (DateTime.Now.Subtract(cached.cacheTime).TotalHours < cacheExpiryHours)
            {
                // For Mapillary, we store a single texture but could expand this
                onComplete?.Invoke(new List<Texture2D> { cached.texture }, null);
                yield break;
            }
        }
        
        // Mapillary API - Search for images near coordinates
        float searchRadius = 100; // meters
        string mapillaryUrl = $"https://graph.mapillary.com/images" +
                             $"?access_token=MLY|4142433049200173|72206abe5035850d6743b23a49c41333" + // Public token
                             $"&fields=id,geometry,thumb_1024_url" +
                             $"&bbox={longitude-0.001},{latitude-0.001},{longitude+0.001},{latitude+0.001}" +
                             $"&limit=5";
        
        using (UnityWebRequest request = UnityWebRequest.Get(mapillaryUrl))
        {
            request.timeout = 15;
            yield return request.SendWebRequest();
            
            if (request.result == UnityWebRequest.Result.Success)
            {
                try
                {
                    MapillaryImageResponse response = JsonConvert.DeserializeObject<MapillaryImageResponse>(request.downloadHandler.text);
                    
                    if (response.data != null && response.data.Length > 0)
                    {
                        List<Texture2D> images = new List<Texture2D>();
                        
                        // Download first few images
                        int maxImages = Mathf.Min(3, response.data.Length);
                        for (int i = 0; i < maxImages; i++)
                        {
                            var imageData = response.data[i];
                            if (!string.IsNullOrEmpty(imageData.thumb_1024_url))
                            {
                                yield return StartCoroutine(DownloadMapillaryImage(imageData.thumb_1024_url, (texture) =>
                                {
                                    if (texture != null)
                                    {
                                        images.Add(texture);
                                    }
                                }));
                            }
                        }
                        
                        if (images.Count > 0)
                        {
                            // Cache the first image
                            CacheImage(cacheKey, images[0], "Mapillary");
                            onComplete?.Invoke(images, null);
                        }
                        else
                        {
                            onComplete?.Invoke(null, "No valid images found");
                        }
                    }
                    else
                    {
                        onComplete?.Invoke(null, "No images found in area");
                    }
                }
                catch (Exception e)
                {
                    onComplete?.Invoke(null, $"JSON parsing error: {e.Message}");
                }
            }
            else
            {
                onComplete?.Invoke(null, request.error);
            }
        }
    }
    
    private IEnumerator DownloadMapillaryImage(string imageUrl, System.Action<Texture2D> onComplete)
    {
        using (UnityWebRequest request = UnityWebRequestTexture.GetTexture(imageUrl))
        {
            request.timeout = 10;
            yield return request.SendWebRequest();
            
            if (request.result == UnityWebRequest.Result.Success)
            {
                Texture2D texture = DownloadHandlerTexture.GetContent(request);
                onComplete?.Invoke(texture);
            }
            else
            {
                onComplete?.Invoke(null);
            }
        }
    }
    
    private void CacheImage(string key, Texture2D texture, string source)
    {
        // Remove oldest if cache is full
        if (imageCache.Count >= maxCacheSize)
        {
            string oldestKey = cacheOrder.Dequeue();
            if (imageCache.ContainsKey(oldestKey))
            {
                if (imageCache[oldestKey].texture != null)
                {
                    DestroyImmediate(imageCache[oldestKey].texture);
                }
                imageCache.Remove(oldestKey);
            }
        }
        
        // Add new image to cache
        imageCache[key] = new CachedImage
        {
            texture = texture,
            cacheTime = DateTime.Now,
            source = source
        };
        cacheOrder.Enqueue(key);
    }
    
    public void ClearCache()
    {
        foreach (var cached in imageCache.Values)
        {
            if (cached.texture != null)
            {
                DestroyImmediate(cached.texture);
            }
        }
        imageCache.Clear();
        cacheOrder.Clear();
    }
    
    private void OnDestroy()
    {
        ClearCache();
    }
    
    // Utility method to get NASA API key
    public void SetNASAAPIKey(string apiKey)
    {
        nasaAPIKey = apiKey;
    }
    
    // Method to test API connectivity
    public void TestAPIs(float testLat = 40.7128f, float testLon = -74.0060f)
    {
        StartCoroutine(TestAPIConnectivity(testLat, testLon));
    }
    
    private IEnumerator TestAPIConnectivity(float lat, float lon)
    {
        Debug.Log("Testing NASA Earth Imagery API...");
        yield return StartCoroutine(FetchNASAImagery(lat, lon, (texture, error) =>
        {
            if (texture != null)
            {
                Debug.Log("✅ NASA API working - Image received");
            }
            else
            {
                Debug.LogError($"❌ NASA API failed: {error}");
            }
        }));
        
        Debug.Log("Testing Mapillary API...");
        yield return StartCoroutine(FetchMapillaryImages(lat, lon, (images, error) =>
        {
            if (images != null && images.Count > 0)
            {
                Debug.Log($"✅ Mapillary API working - {images.Count} images received");
            }
            else
            {
                Debug.LogError($"❌ Mapillary API failed: {error}");
            }
        }));
    }
}

