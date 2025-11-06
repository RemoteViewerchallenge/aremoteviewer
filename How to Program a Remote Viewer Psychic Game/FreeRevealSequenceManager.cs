using UnityEngine;
using UnityEngine.UI;
using System.Collections;
using System.Collections.Generic;
using TMPro;
using DG.Tweening;

public class FreeRevealSequenceManager : MonoBehaviour
{
    [Header("UI References")]
    public RawImage satelliteImageDisplay;
    public RawImage streetImageDisplay;
    public GameObject imageGallery;
    public Transform galleryContainer;
    public GameObject galleryImagePrefab;
    
    [Header("Information Display")]
    public TextMeshProUGUI locationNameText;
    public TextMeshProUGUI coordinatesText;
    public TextMeshProUGUI weatherInfoText;
    public GameObject loadingIndicator;
    public Slider loadingProgress;
    
    [Header("Animation Settings")]
    public float zoomDuration = 3f;
    public float fadeDuration = 1f;
    public float galleryRevealDelay = 2f;
    public AnimationCurve zoomCurve = AnimationCurve.EaseInOut(0, 0, 1, 1);
    
    [Header("Audio")]
    public AudioSource audioSource;
    public AudioClip zoomSound;
    public AudioClip revealSound;
    
    private FreeImageryManager imageryManager;
    private WeatherAPIManager weatherManager;
    private List<GameObject> galleryImages;
    private bool isRevealing = false;
    
    private void Start()
    {
        imageryManager = FindObjectOfType<FreeImageryManager>();
        weatherManager = FindObjectOfType<WeatherAPIManager>();
        galleryImages = new List<GameObject>();
        
        // Initially hide all reveal elements
        satelliteImageDisplay.gameObject.SetActive(false);
        streetImageDisplay.gameObject.SetActive(false);
        imageGallery.SetActive(false);
        locationNameText.gameObject.SetActive(false);
        coordinatesText.gameObject.SetActive(false);
        weatherInfoText.gameObject.SetActive(false);
    }
    
    public void StartRevealSequence(Target target)
    {
        if (isRevealing) return;
        
        StartCoroutine(ExecuteRevealSequence(target));
    }
    
    private IEnumerator ExecuteRevealSequence(Target target)
    {
        isRevealing = true;
        
        // Show loading indicator
        loadingIndicator.SetActive(true);
        loadingProgress.value = 0f;
        
        // Phase 1: Fetch all imagery and data
        yield return StartCoroutine(FetchAllData(target));
        
        // Phase 2: Dramatic satellite zoom reveal
        yield return StartCoroutine(SatelliteZoomSequence(target));
        
        // Phase 3: Street-level image gallery reveal
        yield return StartCoroutine(StreetLevelReveal(target));
        
        // Phase 4: Information overlay
        yield return StartCoroutine(InformationReveal(target));
        
        // Hide loading indicator
        loadingIndicator.SetActive(false);
        isRevealing = false;
    }
    
    private IEnumerator FetchAllData(Target target)
    {
        float progress = 0f;
        bool imageryComplete = false;
        bool weatherComplete = false;
        
        FreeImageryManager.ImageryResult imageryResult = null;
        WeatherData weatherData = null;
        
        // Fetch imagery
        imageryManager.GetLocationImagery(target.latitude, target.longitude, target.name, (result) =>
        {
            imageryResult = result;
            imageryComplete = true;
            progress += 0.7f;
            loadingProgress.value = progress;
        });
        
        // Fetch weather data
        if (weatherManager != null)
        {
            weatherManager.GetCurrentWeather(target.latitude, target.longitude, 
                (weather) =>
                {
                    weatherData = weather;
                    weatherComplete = true;
                    progress += 0.3f;
                    loadingProgress.value = progress;
                },
                (error) =>
                {
                    Debug.LogWarning($"Weather fetch failed: {error}");
                    weatherComplete = true;
                    progress += 0.3f;
                    loadingProgress.value = progress;
                });
        }
        else
        {
            weatherComplete = true;
            progress += 0.3f;
            loadingProgress.value = progress;
        }
        
        // Wait for both to complete
        while (!imageryComplete || !weatherComplete)
        {
            yield return new WaitForSeconds(0.1f);
        }
        
        // Store results for later use
        target.imageryResult = imageryResult;
        target.weatherData = weatherData;
        
        loadingProgress.value = 1f;
        yield return new WaitForSeconds(0.5f);
    }
    
    private IEnumerator SatelliteZoomSequence(Target target)
    {
        if (target.imageryResult?.nasaImage == null)
        {
            Debug.LogWarning("No NASA satellite image available for reveal");
            yield break;
        }
        
        // Setup satellite image display
        satelliteImageDisplay.texture = target.imageryResult.nasaImage;
        satelliteImageDisplay.gameObject.SetActive(true);
        
        // Start with zoomed out view
        satelliteImageDisplay.transform.localScale = Vector3.one * 0.1f;
        satelliteImageDisplay.color = new Color(1, 1, 1, 0);
        
        // Play zoom sound
        if (audioSource && zoomSound)
        {
            audioSource.PlayOneShot(zoomSound);
        }
        
        // Dramatic zoom and fade in
        Sequence zoomSequence = DOTween.Sequence();
        zoomSequence.Append(satelliteImageDisplay.DOFade(1f, fadeDuration * 0.5f));
        zoomSequence.Join(satelliteImageDisplay.transform.DOScale(Vector3.one, zoomDuration).SetEase(zoomCurve));
        
        yield return zoomSequence.WaitForCompletion();
        
        // Brief pause to appreciate the satellite view
        yield return new WaitForSeconds(1f);
    }
    
    private IEnumerator StreetLevelReveal(Target target)
    {
        if (target.imageryResult?.mapillaryImages == null || target.imageryResult.mapillaryImages.Count == 0)
        {
            Debug.LogWarning("No Mapillary street images available");
            yield break;
        }
        
        // Play reveal sound
        if (audioSource && revealSound)
        {
            audioSource.PlayOneShot(revealSound);
        }
        
        // Clear any existing gallery images
        ClearGallery();
        
        // Create gallery images
        foreach (var streetImage in target.imageryResult.mapillaryImages)
        {
            GameObject galleryItem = Instantiate(galleryImagePrefab, galleryContainer);
            RawImage imageComponent = galleryItem.GetComponent<RawImage>();
            
            if (imageComponent != null)
            {
                imageComponent.texture = streetImage;
                imageComponent.color = new Color(1, 1, 1, 0); // Start transparent
            }
            
            galleryImages.Add(galleryItem);
        }
        
        // Show gallery container
        imageGallery.SetActive(true);
        
        // Animate gallery images appearing one by one
        for (int i = 0; i < galleryImages.Count; i++)
        {
            RawImage imageComponent = galleryImages[i].GetComponent<RawImage>();
            if (imageComponent != null)
            {
                imageComponent.DOFade(1f, fadeDuration);
                yield return new WaitForSeconds(0.3f); // Stagger the reveals
            }
        }
        
        yield return new WaitForSeconds(0.5f);
    }
    
    private IEnumerator InformationReveal(Target target)
    {
        // Prepare information texts
        locationNameText.text = target.name;
        coordinatesText.text = $"Coordinates: {target.latitude:F4}°, {target.longitude:F4}°";
        
        if (target.weatherData != null && weatherManager != null)
        {
            var descriptors = weatherManager.GetWeatherDescriptors(target.weatherData);
            weatherInfoText.text = $"Current Weather: {descriptors.temperatureCategory}, {descriptors.cloudCategory}";
        }
        else
        {
            weatherInfoText.text = "Weather data unavailable";
        }
        
        // Show information elements with fade-in animation
        locationNameText.gameObject.SetActive(true);
        coordinatesText.gameObject.SetActive(true);
        weatherInfoText.gameObject.SetActive(true);
        
        locationNameText.color = new Color(locationNameText.color.r, locationNameText.color.g, locationNameText.color.b, 0);
        coordinatesText.color = new Color(coordinatesText.color.r, coordinatesText.color.g, coordinatesText.color.b, 0);
        weatherInfoText.color = new Color(weatherInfoText.color.r, weatherInfoText.color.g, weatherInfoText.color.b, 0);
        
        // Animate text appearing
        Sequence textSequence = DOTween.Sequence();
        textSequence.Append(locationNameText.DOFade(1f, fadeDuration));
        textSequence.Append(coordinatesText.DOFade(1f, fadeDuration));
        textSequence.Append(weatherInfoText.DOFade(1f, fadeDuration));
        
        yield return textSequence.WaitForCompletion();
    }
    
    private void ClearGallery()
    {
        foreach (var galleryImage in galleryImages)
        {
            if (galleryImage != null)
            {
                DestroyImmediate(galleryImage);
            }
        }
        galleryImages.Clear();
    }
    
    public void ResetRevealSequence()
    {
        // Stop any ongoing animations
        DOTween.KillAll();
        
        // Hide all reveal elements
        satelliteImageDisplay.gameObject.SetActive(false);
        streetImageDisplay.gameObject.SetActive(false);
        imageGallery.SetActive(false);
        locationNameText.gameObject.SetActive(false);
        coordinatesText.gameObject.SetActive(false);
        weatherInfoText.gameObject.SetActive(false);
        loadingIndicator.SetActive(false);
        
        // Clear gallery
        ClearGallery();
        
        isRevealing = false;
    }
    
    public void SkipToEnd()
    {
        if (!isRevealing) return;
        
        // Complete all animations immediately
        DOTween.CompleteAll();
        
        // Ensure all elements are visible and at final state
        if (satelliteImageDisplay.gameObject.activeSelf)
        {
            satelliteImageDisplay.color = Color.white;
            satelliteImageDisplay.transform.localScale = Vector3.one;
        }
        
        foreach (var galleryImage in galleryImages)
        {
            RawImage imageComponent = galleryImage.GetComponent<RawImage>();
            if (imageComponent != null)
            {
                imageComponent.color = Color.white;
            }
        }
        
        locationNameText.color = Color.white;
        coordinatesText.color = Color.white;
        weatherInfoText.color = Color.white;
        
        loadingIndicator.SetActive(false);
        isRevealing = false;
    }
    
    private void OnDestroy()
    {
        DOTween.KillAll();
        ClearGallery();
    }
}

// Extension to Target class to store imagery and weather data
public static class TargetExtensions
{
    private static Dictionary<Target, FreeImageryManager.ImageryResult> imageryResults = 
        new Dictionary<Target, FreeImageryManager.ImageryResult>();
    private static Dictionary<Target, WeatherData> weatherDataCache = 
        new Dictionary<Target, WeatherData>();
    
    public static FreeImageryManager.ImageryResult imageryResult
    {
        get => imageryResults.ContainsKey(this) ? imageryResults[this] : null;
        set => imageryResults[this] = value;
    }
    
    public static WeatherData weatherData
    {
        get => weatherDataCache.ContainsKey(this) ? weatherDataCache[this] : null;
        set => weatherDataCache[this] = value;
    }
}

