import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Image,
  ScrollView,
  ActivityIndicator,
  ImageBackground,
  Alert,
} from "react-native";
import { useState, useRef } from "react";
import { CameraView, useCameraPermissions } from "expo-camera";
import * as ImagePicker from "expo-image-picker";
import { MaterialCommunityIcons as Icon } from "@expo/vector-icons";
import { predictDisease, PredictionResponse } from "../services/api.service";

export default function PlantDiseases() {
  const [permission, requestPermission] = useCameraPermissions();
  const cameraRef = useRef<CameraView>(null);

  const [imageUri, setImageUri] = useState<string | null>(null);
  const [step, setStep] = useState<"capture" | "diagnosing" | "result">(
    "capture"
  );
  const [isCameraActive, setIsCameraActive] = useState(false);
  const [predictionResult, setPredictionResult] = useState<PredictionResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const takePhoto = async () => {
    const photo = await cameraRef.current?.takePictureAsync();
    if (photo) {
      setImageUri(photo.uri);
      setIsCameraActive(false);
      setStep("diagnosing");
      performDiagnosis(photo.uri);
    }
  };

  const pickFromGallery = async () => {
    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ImagePicker.MediaTypeOptions.Images,
      quality: 1,
    });

    if (!result.canceled) {
      setImageUri(result.assets[0].uri);
      setStep("diagnosing");
      performDiagnosis(result.assets[0].uri);
    }
  };

  const performDiagnosis = async (imageUri: string) => {
    try {
      setError(null);
      const result = await predictDisease(imageUri);
      
      if (result.success) {
        setPredictionResult(result);
        setStep("result");
      } else {
        throw new Error(result.error || "Prediction failed");
      }
    } catch (err: any) {
      console.error("Diagnosis error:", err);
      setError(err.message || "Failed to analyze image");
      
      Alert.alert(
        "Diagnosis Failed",
        err.message || "Failed to analyze image. Please check your connection and try again.",
        [
          {
            text: "Retry",
            onPress: () => performDiagnosis(imageUri),
          },
          {
            text: "Cancel",
            onPress: resetCapture,
            style: "cancel",
          },
        ]
      );
    }
  };

  const resetCapture = () => {
    setStep("capture");
    setImageUri(null);
    setIsCameraActive(false);
    setPredictionResult(null);
    setError(null);
  };

  // PERMISSION HANDLING
  if (!permission?.granted) {
    return (
      <View style={styles.permissionContainer}>
        <View style={styles.permissionCard}>
          <View style={styles.iconCircle}>
            <Icon name="camera-off" size={48} color="#00C853" />
          </View>
          <Text style={styles.permissionTitle}>Camera Access Required</Text>
          <Text style={styles.permissionText}>
            We need camera access to photograph your crops and detect diseases
          </Text>
          <TouchableOpacity
            style={styles.primaryBtn}
            onPress={requestPermission}
          >
            <Icon name="camera" size={20} color="#fff" />
            <Text style={styles.primaryText}>Allow Camera Access</Text>
          </TouchableOpacity>
        </View>
      </View>
    );
  }

  // STEP 1 – CAPTURE / UPLOAD
  if (step === "capture") {
    if (isCameraActive) {
      return (
        <View style={styles.cameraContainer}>
          <CameraView ref={cameraRef} style={styles.fullCamera}>
            <View style={styles.cameraOverlay}>
              <TouchableOpacity
                style={styles.closeButton}
                onPress={() => setIsCameraActive(false)}
              >
                <Icon name="close" size={28} color="#fff" />
              </TouchableOpacity>

              <View style={styles.cameraGuide}>
                <View style={styles.guideBorder} />
                <Text style={styles.guideText}>
                  Position the affected leaf in the frame
                </Text>
              </View>

              <TouchableOpacity style={styles.captureButton} onPress={takePhoto}>
                <View style={styles.captureButtonInner} />
              </TouchableOpacity>
            </View>
          </CameraView>
        </View>
      );
    }

    return (
      <ImageBackground
        source={{
          uri: "https://images.unsplash.com/photo-1530836369250-ef72a3f5cda8?w=800",
        }}
        style={styles.heroBackground}
        resizeMode="cover"
      >
        <View style={styles.overlay} />
        <ScrollView 
          style={styles.container}
          contentContainerStyle={styles.scrollContent}
        >
          <View style={styles.heroContent}>
            <View style={styles.heroIconCircle}>
              <Icon name="leaf" size={56} color="#00C853" />
            </View>
            <Text style={styles.heroTitle}>Plant Disease Detection</Text>
            <Text style={styles.heroSubtitle}>
              AI-powered diagnosis to protect your crops
            </Text>
          </View>

          <View style={styles.actionCard}>
            <Text style={styles.actionCardTitle}>Get Started</Text>
            <Text style={styles.actionCardSubtitle}>
              Take or upload a photo to identify diseases
            </Text>

            <TouchableOpacity
              style={styles.primaryBtn}
              onPress={() => setIsCameraActive(true)}
            >
              <Icon name="camera" size={22} color="#fff" />
              <Text style={styles.primaryText}>Open Camera</Text>
            </TouchableOpacity>

            <TouchableOpacity
              style={styles.secondaryBtn}
              onPress={pickFromGallery}
            >
              <Icon name="image" size={22} color="#00C853" />
              <Text style={styles.secondaryText}>Upload from Gallery</Text>
            </TouchableOpacity>
          </View>

          <View style={styles.tipsCard}>
            <Text style={styles.tipsTitle}>Tips for Best Results</Text>
            
            <View style={styles.tipItem}>
              <Icon name="lightbulb-on" size={20} color="#00C853" />
              <Text style={styles.tipText}>Use natural lighting</Text>
            </View>
            
            <View style={styles.tipItem}>
              <Icon name="focus-field" size={20} color="#00C853" />
              <Text style={styles.tipText}>Focus on affected areas</Text>
            </View>
            
            <View style={styles.tipItem}>
              <Icon name="image-multiple" size={20} color="#00C853" />
              <Text style={styles.tipText}>Capture close-up shots</Text>
            </View>
          </View>
        </ScrollView>
      </ImageBackground>
    );
  }

  // STEP 2 – DIAGNOSING
  if (step === "diagnosing") {
    return (
      <View style={styles.diagnosingContainer}>
        <View style={styles.diagnosingCard}>
          <View style={styles.diagnosingImageWrapper}>
            {imageUri && (
              <Image source={{ uri: imageUri }} style={styles.diagnosingImage} />
            )}
            <View style={styles.diagnosingOverlay}>
              <View style={styles.scanLine} />
            </View>
          </View>

          <View style={styles.loadingSection}>
            <ActivityIndicator size="large" color="#00C853" />
            <Text style={styles.diagnosingTitle}>Analyzing Crop Health</Text>
            <Text style={styles.diagnosingSubtext}>
              Our AI is identifying the crop and detecting diseases
            </Text>

            <View style={styles.progressSteps}>
              <View style={styles.progressStep}>
                <Icon name="check-circle" size={20} color="#00C853" />
                <Text style={styles.progressText}>Image uploaded</Text>
              </View>
              <View style={styles.progressStep}>
                <ActivityIndicator size="small" color="#00C853" />
                <Text style={styles.progressText}>Analyzing...</Text>
              </View>
              <View style={styles.progressStep}>
                <Icon name="circle-outline" size={20} color="#ccc" />
                <Text style={[styles.progressText, { color: "#ccc" }]}>
                  Generating report
                </Text>
              </View>
            </View>
          </View>
        </View>
      </View>
    );
  }

  // STEP 3 – RESULT
  return (
    <ScrollView style={styles.resultContainer}>
      {/* Header */}
      <View style={styles.resultHeader}>
        <TouchableOpacity onPress={resetCapture}>
          <Icon name="arrow-left" size={24} color="#1a1a1a" />
        </TouchableOpacity>
        <Text style={styles.resultHeaderTitle}>Diagnosis Result</Text>
        <TouchableOpacity>
          <Icon name="share-variant" size={24} color="#1a1a1a" />
        </TouchableOpacity>
      </View>

      {/* Image with Overlay */}
      {imageUri && (
        <View style={styles.resultImageCard}>
          <Image source={{ uri: imageUri }} style={styles.resultImage} />
          {predictionResult && (
            <View style={styles.confidenceBadge}>
              <Icon name="check-circle" size={18} color="#fff" />
              <Text style={styles.confidenceText}>
                {Math.round(predictionResult.confidence * 100)}% Match
              </Text>
            </View>
          )}
        </View>
      )}

      {/* Disease Card */}
      {predictionResult && (
        <View style={styles.diseaseCard}>
          <View style={styles.diseaseHeader}>
            <View style={styles.diseaseIconCircle}>
              <Icon name="alert-circle" size={36} color="#FF6B4A" />
            </View>
            <View style={styles.diseaseInfoSection}>
              <Text style={styles.diseaseName}>
                {predictionResult.predicted_class.replace(/_/g, ' ')}
              </Text>
              <Text style={styles.diseaseScientific}>
                Detected by AI Analysis
              </Text>
            </View>
          </View>

          <View style={styles.severityRow}>
            <View style={styles.severityBadge}>
              <Icon name="alert" size={14} color="#FF6B4A" />
              <Text style={styles.severityText}>
                {predictionResult.confidence > 0.8 ? "High" : predictionResult.confidence > 0.6 ? "Moderate" : "Low"} Confidence
              </Text>
            </View>
            <View style={styles.confidenceBadgeSmall}>
              <Text style={styles.confidenceTextSmall}>
                {Math.round(predictionResult.confidence * 100)}% Confidence
              </Text>
            </View>
          </View>

          <Text style={styles.diseaseDescription}>
            AI analysis detected this condition with {Math.round(predictionResult.confidence * 100)}% confidence. 
            Please consult with an agricultural expert for proper treatment recommendations.
          </Text>
        </View>
      )}

      {/* Top 3 Predictions */}
      {predictionResult && predictionResult.top_3_predictions && (
        <View style={styles.sectionCard}>
          <Text style={styles.sectionTitle}>Alternative Possibilities</Text>
          {predictionResult.top_3_predictions.map((pred, index) => (
            <View key={index} style={styles.symptomItem}>
              <View style={styles.symptomDot} />
              <Text style={styles.symptomText}>
                {pred.class.replace(/_/g, ' ')} - {Math.round(pred.confidence * 100)}%
              </Text>
            </View>
          ))}
        </View>
      )}

      {/* Immediate Actions */}
      <View style={styles.sectionCard}>
        <Text style={styles.sectionTitle}>Recommended Actions</Text>
        
        <View style={styles.actionItem}>
          <View style={styles.actionNumber}>
            <Text style={styles.actionNumberText}>1</Text>
          </View>
          <View style={styles.actionContent}>
            <Text style={styles.actionTitle}>Consult an Expert</Text>
            <Text style={styles.actionDescription}>
              Contact a local agricultural extension officer or plant pathologist for confirmation
            </Text>
            <View style={styles.priorityBadge}>
              <Text style={styles.priorityText}>HIGH PRIORITY</Text>
            </View>
          </View>
        </View>

        <View style={styles.actionItem}>
          <View style={styles.actionNumber}>
            <Text style={styles.actionNumberText}>2</Text>
          </View>
          <View style={styles.actionContent}>
            <Text style={styles.actionTitle}>Isolate Affected Plants</Text>
            <Text style={styles.actionDescription}>
              Separate infected plants to prevent spread to healthy crops
            </Text>
            <View style={styles.priorityBadge}>
              <Text style={styles.priorityText}>HIGH PRIORITY</Text>
            </View>
          </View>
        </View>

        <View style={styles.actionItem}>
          <View style={styles.actionNumber}>
            <Text style={styles.actionNumberText}>3</Text>
          </View>
          <View style={styles.actionContent}>
            <Text style={styles.actionTitle}>Monitor Other Plants</Text>
            <Text style={styles.actionDescription}>
              Regularly inspect nearby plants for similar symptoms
            </Text>
            <View style={[styles.priorityBadge, styles.priorityMedium]}>
              <Text style={styles.priorityText}>MEDIUM PRIORITY</Text>
            </View>
          </View>
        </View>
      </View>

      {/* Recommended Products */}
      <View style={styles.sectionCard}>
        <Text style={styles.sectionTitle}>Recommended Products</Text>
        
        <View style={styles.productCard}>
          <View style={styles.productHeader}>
            <View style={styles.productIconCircle}>
              <Icon name="flask" size={24} color="#00C853" />
            </View>
            <View style={styles.productInfo}>
              <Text style={styles.productName}>Copper Fungicide</Text>
              <View style={styles.organicBadge}>
                <Text style={styles.organicText}>Organic</Text>
              </View>
            </View>
          </View>
          <View style={styles.productDetails}>
            <View style={styles.productDetailRow}>
              <Icon name="water" size={16} color="#666" />
              <Text style={styles.productDetailLabel}>Dosage:</Text>
              <Text style={styles.productDetailValue}>2 tbsp per gallon</Text>
            </View>
            <View style={styles.productDetailRow}>
              <Icon name="calendar-clock" size={16} color="#666" />
              <Text style={styles.productDetailLabel}>Frequency:</Text>
              <Text style={styles.productDetailValue}>Every 7-10 days</Text>
            </View>
          </View>
        </View>

        <View style={styles.productCard}>
          <View style={styles.productHeader}>
            <View style={styles.productIconCircle}>
              <Icon name="flask" size={24} color="#9C27B0" />
            </View>
            <View style={styles.productInfo}>
              <Text style={styles.productName}>Neem Oil</Text>
              <View style={styles.organicBadge}>
                <Text style={styles.organicText}>Organic</Text>
              </View>
            </View>
          </View>
          <View style={styles.productDetails}>
            <View style={styles.productDetailRow}>
              <Icon name="water" size={16} color="#666" />
              <Text style={styles.productDetailLabel}>Dosage:</Text>
              <Text style={styles.productDetailValue}>2 tbsp per gallon</Text>
            </View>
            <View style={styles.productDetailRow}>
              <Icon name="calendar-clock" size={16} color="#666" />
              <Text style={styles.productDetailLabel}>Frequency:</Text>
              <Text style={styles.productDetailValue}>Every 7 days</Text>
            </View>
          </View>
        </View>
      </View>

      {/* Treatment Schedule */}
      <View style={styles.sectionCard}>
        <Text style={styles.sectionTitle}>Treatment Schedule</Text>
        
        <View style={styles.calendarCard}>
          {/* Week Header */}
          <View style={styles.weekHeader}>
            <Text style={styles.weekTitle}>Treatment Plan - 3 Weeks</Text>
          </View>

          {/* Day 0 */}
          <View style={styles.calendarDay}>
            <View style={styles.dayNumber}>
              <Text style={styles.dayNumberText}>Day 1</Text>
              <Text style={styles.dayDate}>Today</Text>
            </View>
            <View style={styles.dayContent}>
              <View style={styles.dayEvent}>
                <View style={styles.eventDot} />
                <Text style={styles.eventText}>Remove infected leaves</Text>
              </View>
              <View style={styles.dayEvent}>
                <View style={styles.eventDot} />
                <Text style={styles.eventText}>Apply copper fungicide</Text>
              </View>
            </View>
          </View>

          {/* Day 7 */}
          <View style={styles.calendarDay}>
            <View style={styles.dayNumber}>
              <Text style={styles.dayNumberText}>Day 7</Text>
              <Text style={styles.dayDate}>Jan 12</Text>
            </View>
            <View style={styles.dayContent}>
              <View style={styles.dayEvent}>
                <View style={styles.eventDot} />
                <Text style={styles.eventText}>Second fungicide application</Text>
              </View>
              <View style={styles.dayEvent}>
                <View style={styles.eventDot} />
                <Text style={styles.eventText}>Inspect plant progress</Text>
              </View>
            </View>
          </View>

          {/* Day 14 */}
          <View style={styles.calendarDay}>
            <View style={styles.dayNumber}>
              <Text style={styles.dayNumberText}>Day 14</Text>
              <Text style={styles.dayDate}>Jan 19</Text>
            </View>
            <View style={styles.dayContent}>
              <View style={styles.dayEvent}>
                <View style={styles.eventDot} />
                <Text style={styles.eventText}>Third treatment application</Text>
              </View>
              <View style={styles.dayEvent}>
                <View style={styles.eventDot} />
                <Text style={styles.eventText}>Assess improvement</Text>
              </View>
            </View>
          </View>

          {/* Day 21 */}
          <View style={styles.calendarDay}>
            <View style={styles.dayNumber}>
              <Text style={styles.dayNumberText}>Day 21</Text>
              <Text style={styles.dayDate}>Jan 26</Text>
            </View>
            <View style={styles.dayContent}>
              <View style={styles.dayEvent}>
                <View style={[styles.eventDot, { backgroundColor: "#00C853" }]} />
                <Text style={styles.eventText}>Final inspection</Text>
              </View>
              <View style={styles.dayEvent}>
                <View style={[styles.eventDot, { backgroundColor: "#00C853" }]} />
                <Text style={styles.eventText}>Continue monitoring</Text>
              </View>
            </View>
          </View>
        </View>
      </View>

      {/* Preventive Measures */}
      <View style={styles.sectionCard}>
        <Text style={styles.sectionTitle}>Preventive Measures</Text>
        
        <View style={styles.preventiveItem}>
          <Icon name="shield-check" size={20} color="#00C853" />
          <Text style={styles.preventiveText}>
            Water at base of plants, avoid wetting leaves
          </Text>
        </View>
        
        <View style={styles.preventiveItem}>
          <Icon name="shield-check" size={20} color="#00C853" />
          <Text style={styles.preventiveText}>
            Mulch around plants to prevent soil splash
          </Text>
        </View>
        
        <View style={styles.preventiveItem}>
          <Icon name="shield-check" size={20} color="#00C853" />
          <Text style={styles.preventiveText}>
            Rotate crops annually
          </Text>
        </View>
        
        <View style={styles.preventiveItem}>
          <Icon name="shield-check" size={20} color="#00C853" />
          <Text style={styles.preventiveText}>
            Use resistant varieties for next planting
          </Text>
        </View>
      </View>

      {/* Action Buttons */}
      <View style={styles.actionButtons}>
        <TouchableOpacity style={styles.primaryActionBtn}>
          <Icon name="calendar-plus" size={22} color="#fff" />
          <Text style={styles.primaryActionText}>Add to Schedule</Text>
        </TouchableOpacity>
        
        <TouchableOpacity style={styles.secondaryActionBtn}>
          <Icon name="download" size={22} color="#00C853" />
          <Text style={styles.secondaryActionText}>Save Report</Text>
        </TouchableOpacity>
      </View>

      <View style={{ height: 40 }} />
    </ScrollView>

    
  );
}

const styles = StyleSheet.create({
  // Permission Screen
  permissionContainer: {
    flex: 1,
    backgroundColor: "#F8FAF8",
    justifyContent: "center",
    alignItems: "center",
    padding: 20,
  },
  permissionCard: {
    backgroundColor: "#fff",
    borderRadius: 24,
    padding: 32,
    alignItems: "center",
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.1,
    shadowRadius: 16,
    elevation: 8,
    maxWidth: 360,
  },
  iconCircle: {
    width: 96,
    height: 96,
    borderRadius: 48,
    backgroundColor: "#E8F5E9",
    justifyContent: "center",
    alignItems: "center",
    marginBottom: 24,
  },
  permissionTitle: {
    fontSize: 22,
    fontWeight: "700",
    color: "#1a1a1a",
    marginBottom: 12,
    textAlign: "center",
  },
  permissionText: {
    fontSize: 15,
    color: "#666",
    textAlign: "center",
    lineHeight: 22,
    marginBottom: 24,
  },

  // Camera View
  cameraContainer: {
    flex: 1,
    backgroundColor: "#000",
  },
  fullCamera: {
    flex: 1,
  },
  cameraOverlay: {
    flex: 1,
    backgroundColor: "transparent",
  },
  closeButton: {
    position: "absolute",
    top: 50,
    left: 20,
    width: 48,
    height: 48,
    borderRadius: 24,
    backgroundColor: "rgba(0, 0, 0, 0.5)",
    justifyContent: "center",
    alignItems: "center",
  },
  cameraGuide: {
    position: "absolute",
    top: "35%",
    left: "10%",
    right: "10%",
    alignItems: "center",
  },
  guideBorder: {
    width: 280,
    height: 280,
    borderWidth: 3,
    borderColor: "#00C853",
    borderRadius: 20,
    borderStyle: "dashed",
  },
  guideText: {
    marginTop: 20,
    fontSize: 16,
    color: "#fff",
    fontWeight: "600",
    textAlign: "center",
    backgroundColor: "rgba(0, 0, 0, 0.5)",
    paddingHorizontal: 20,
    paddingVertical: 10,
    borderRadius: 20,
  },
  captureButton: {
    position: "absolute",
    bottom: 40,
    alignSelf: "center",
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: "#fff",
    justifyContent: "center",
    alignItems: "center",
  },
  captureButtonInner: {
    width: 68,
    height: 68,
    borderRadius: 34,
    backgroundColor: "#00C853",
  },

  // Capture Screen
  heroBackground: {
    flex: 1,
  },
  overlay: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: "rgba(0, 0, 0, 0.5)",
  },
  container: {
    flex: 1,
  },
  scrollContent: {
    paddingTop: 60,
    paddingBottom: 40,
  },
  heroContent: {
    alignItems: "center",
    paddingHorizontal: 20,
    marginBottom: 40,
  },
  heroIconCircle: {
    width: 120,
    height: 120,
    borderRadius: 60,
    backgroundColor: "rgba(255, 255, 255, 0.95)",
    justifyContent: "center",
    alignItems: "center",
    marginBottom: 24,
    shadowColor: "#00C853",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 12,
    elevation: 8,
  },
  heroTitle: {
    fontSize: 32,
    fontWeight: "700",
    color: "#fff",
    marginBottom: 12,
    textAlign: "center",
    textShadowColor: "rgba(0, 0, 0, 0.5)",
    textShadowOffset: { width: 0, height: 2 },
    textShadowRadius: 4,
  },
  heroSubtitle: {
    fontSize: 16,
    color: "#fff",
    textAlign: "center",
    textShadowColor: "rgba(0, 0, 0, 0.5)",
    textShadowOffset: { width: 0, height: 1 },
    textShadowRadius: 3,
  },
  actionCard: {
    backgroundColor: "#fff",
    marginHorizontal: 20,
    borderRadius: 24,
    padding: 24,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 8 },
    shadowOpacity: 0.15,
    shadowRadius: 20,
    elevation: 10,
    marginBottom: 20,
  },
  actionCardTitle: {
    fontSize: 22,
    fontWeight: "700",
    color: "#1a1a1a",
    marginBottom: 8,
  },
  actionCardSubtitle: {
    fontSize: 14,
    color: "#666",
    marginBottom: 24,
  },
  primaryBtn: {
    backgroundColor: "#00C853",
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    paddingVertical: 16,
    borderRadius: 16,
    gap: 10,
    marginBottom: 12,
    shadowColor: "#00C853",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 5,
  },
  primaryText: {
    color: "#fff",
    fontWeight: "700",
    fontSize: 16,
  },
  secondaryBtn: {
    backgroundColor: "#E8F5E9",
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    paddingVertical: 16,
    borderRadius: 16,
    gap: 10,
    borderWidth: 2,
    borderColor: "#00C853",
  },
  secondaryText: {
    color: "#00C853",
    fontWeight: "700",
    fontSize: 16,
  },
  tipsCard: {
    backgroundColor: "rgba(255, 255, 255, 0.95)",
    marginHorizontal: 20,
    borderRadius: 20,
    padding: 20,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.1,
    shadowRadius: 12,
    elevation: 6,
  },
  tipsTitle: {
    fontSize: 18,
    fontWeight: "700",
    color: "#1a1a1a",
    marginBottom: 16,
  },
  tipItem: {
    flexDirection: "row",
    alignItems: "center",
    marginBottom: 12,
    gap: 12,
  },
  tipText: {
    fontSize: 14,
    color: "#333",
    flex: 1,
  },

  // Diagnosing Screen
  diagnosingContainer: {
    flex: 1,
    backgroundColor: "#F8FAF8",
    justifyContent: "center",
    alignItems: "center",
    padding: 20,
  },
  diagnosingCard: {
    backgroundColor: "#fff",
    borderRadius: 24,
    overflow: "hidden",
    width: "100%",
    maxWidth: 400,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 8 },
    shadowOpacity: 0.15,
    shadowRadius: 20,
    elevation: 10,
  },
  diagnosingImageWrapper: {
    position: "relative",
    width: "100%",
    height: 300,
  },
  diagnosingImage: {
    width: "100%",
    height: "100%",
    resizeMode: "cover",
  },
  diagnosingOverlay: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: "rgba(0, 200, 83, 0.1)",
    justifyContent: "center",
    alignItems: "center",
  },
  scanLine: {
    width: "90%",
    height: 3,
    backgroundColor: "#00C853",
    shadowColor: "#00C853",
    shadowOffset: { width: 0, height: 0 },
    shadowOpacity: 0.8,
    shadowRadius: 10,
  },
  loadingSection: {
    padding: 32,
    alignItems: "center",
  },
  diagnosingTitle: {
    fontSize: 20,
    fontWeight: "700",
    color: "#1a1a1a",
    marginTop: 16,
    marginBottom: 8,
  },
  diagnosingSubtext: {
    fontSize: 14,
    color: "#666",
    textAlign: "center",
    marginBottom: 24,
  },
  progressSteps: {
    width: "100%",
    gap: 12,
  },
  progressStep: {
    flexDirection: "row",
    alignItems: "center",
    gap: 12,
  },
  progressText: {
    fontSize: 14,
    color: "#333",
  },

  // Result Screen
  resultContainer: {
    flex: 1,
    backgroundColor: "#F8FAF8",
  },
  resultHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    paddingHorizontal: 20,
    paddingTop: 50,
    paddingBottom: 20,
    backgroundColor: "#F8FAF8",
  },
  resultHeaderTitle: {
    fontSize: 18,
    fontWeight: "700",
    color: "#1a1a1a",
  },
  resultImageCard: {
    marginHorizontal: 20,
    marginBottom: 20,
    borderRadius: 24,
    overflow: "hidden",
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.1,
    shadowRadius: 16,
    elevation: 8,
  },
  resultImage: {
    width: "100%",
    height: 280,
    resizeMode: "cover",
  },
  confidenceBadge: {
    position: "absolute",
    top: 16,
    right: 16,
    backgroundColor: "rgba(0, 200, 83, 0.95)",
    flexDirection: "row",
    alignItems: "center",
    paddingHorizontal: 16,
    paddingVertical: 10,
    borderRadius: 20,
    gap: 6,
    shadowColor: "#00C853",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.3,
    shadowRadius: 6,
  },
  confidenceText: {
    color: "#fff",
    fontSize: 14,
    fontWeight: "700",
  },
  identificationCard: {
    backgroundColor: "#fff",
    marginHorizontal: 20,
    marginBottom: 16,
    borderRadius: 20,
    padding: 20,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 10,
    elevation: 3,
  },
  identificationHeader: {
    flexDirection: "row",
    alignItems: "center",
  },
  cropIconCircle: {
    width: 64,
    height: 64,
    borderRadius: 32,
    backgroundColor: "#E8F5E9",
    justifyContent: "center",
    alignItems: "center",
    marginRight: 16,
  },
  cropInfoSection: {
    flex: 1,
  },
  identifiedLabel: {
    fontSize: 13,
    color: "#999",
    fontWeight: "500",
    marginBottom: 4,
  },
  cropName: {
    fontSize: 22,
    fontWeight: "700",
    color: "#1a1a1a",
    marginBottom: 2,
  },
  scientificName: {
    fontSize: 13,
    color: "#666",
    fontStyle: "italic",
  },
  diseaseCard: {
    backgroundColor: "#fff",
    marginHorizontal: 20,
    marginBottom: 16,
    borderRadius: 20,
    padding: 20,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 10,
    elevation: 3,
  },
  diseaseHeader: {
    flexDirection: "row",
    marginBottom: 16,
  },
  diseaseIconCircle: {
    width: 72,
    height: 72,
    borderRadius: 36,
    backgroundColor: "#FFF3E0",
    justifyContent: "center",
    alignItems: "center",
    marginRight: 16,
  },
  diseaseInfoSection: {
    flex: 1,
    justifyContent: "center",
  },
  diseaseName: {
    fontSize: 24,
    fontWeight: "700",
    color: "#1a1a1a",
    marginBottom: 4,
  },
  diseaseScientific: {
    fontSize: 14,
    color: "#999",
    fontStyle: "italic",
  },
  severityRow: {
    flexDirection: "row",
    gap: 8,
    marginBottom: 16,
  },
  severityBadge: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#FFE8E0",
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 12,
    gap: 4,
  },
  severityText: {
    fontSize: 13,
    fontWeight: "600",
    color: "#FF6B4A",
  },
  confidenceBadgeSmall: {
    backgroundColor: "#E8F5E9",
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 12,
  },
  confidenceTextSmall: {
    fontSize: 13,
    fontWeight: "600",
    color: "#00C853",
  },
  diseaseDescription: {
    fontSize: 14,
    color: "#666",
    lineHeight: 22,
  },
  sectionCard: {
    backgroundColor: "#fff",
    marginHorizontal: 20,
    marginBottom: 16,
    borderRadius: 20,
    padding: 20,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 10,
    elevation: 3,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: "700",
    color: "#1a1a1a",
    marginBottom: 16,
  },
  symptomsList: {
    gap: 12,
  },
  symptomItem: {
    flexDirection: "row",
    alignItems: "flex-start",
    gap: 12,
  },
  symptomDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: "#00C853",
    marginTop: 6,
  },
  symptomText: {
    flex: 1,
    fontSize: 14,
    color: "#333",
    lineHeight: 20,
  },
  actionItem: {
    flexDirection: "row",
    marginBottom: 20,
  },
  actionNumber: {
    width: 48,
    height: 48,
    borderRadius: 24,
    backgroundColor: "#E8F5E9",
    justifyContent: "center",
    alignItems: "center",
    marginRight: 12,
  },
  actionNumberText: {
    fontSize: 20,
    fontWeight: "700",
    color: "#00C853",
  },
  actionContent: {
    flex: 1,
  },
  actionTitle: {
    fontSize: 17,
    fontWeight: "700",
    color: "#1a1a1a",
    marginBottom: 6,
  },
  actionDescription: {
    fontSize: 14,
    color: "#666",
    lineHeight: 20,
    marginBottom: 8,
  },
  priorityBadge: {
    backgroundColor: "#FFE8E0",
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 8,
    alignSelf: "flex-start",
  },
  priorityMedium: {
    backgroundColor: "#FFF8E1",
  },
  priorityText: {
    fontSize: 11,
    fontWeight: "700",
    color: "#FF6B4A",
    letterSpacing: 0.5,
  },
  productCard: {
    backgroundColor: "#F8FAF8",
    borderRadius: 16,
    padding: 16,
    marginBottom: 12,
  },
  productHeader: {
    flexDirection: "row",
    marginBottom: 12,
  },
  productIconCircle: {
    width: 48,
    height: 48,
    borderRadius: 24,
    backgroundColor: "#E8F5E9",
    justifyContent: "center",
    alignItems: "center",
    marginRight: 12,
  },
  productInfo: {
    flex: 1,
    justifyContent: "center",
  },
  productName: {
    fontSize: 16,
    fontWeight: "700",
    color: "#1a1a1a",
    marginBottom: 6,
  },
  organicBadge: {
    backgroundColor: "#E8F5E9",
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 8,
    alignSelf: "flex-start",
  },
  organicText: {
    fontSize: 12,
    fontWeight: "600",
    color: "#00C853",
  },
  productDetails: {
    gap: 8,
  },
  productDetailRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 8,
  },
  productDetailLabel: {
    fontSize: 14,
    fontWeight: "600",
    color: "#666",
  },
  productDetailValue: {
    fontSize: 14,
    color: "#333",
    flex: 1,
  },
  calendarCard: {
    backgroundColor: "#F8FAF8",
    borderRadius: 16,
    overflow: "hidden",
  },
  weekHeader: {
    backgroundColor: "#00C853",
    padding: 16,
  },
  weekTitle: {
    fontSize: 16,
    fontWeight: "700",
    color: "#fff",
    textAlign: "center",
  },
  calendarDay: {
    flexDirection: "row",
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: "#E8F5E9",
  },
  dayNumber: {
    width: 80,
    marginRight: 16,
  },
  dayNumberText: {
    fontSize: 16,
    fontWeight: "700",
    color: "#1a1a1a",
    marginBottom: 2,
  },
  dayDate: {
    fontSize: 13,
    color: "#666",
  },
  dayContent: {
    flex: 1,
    gap: 8,
  },
  dayEvent: {
    flexDirection: "row",
    alignItems: "center",
    gap: 10,
  },
  eventDot: {
    width: 10,
    height: 10,
    borderRadius: 5,
    backgroundColor: "#FF6B4A",
  },
  eventText: {
    fontSize: 14,
    color: "#333",
    flex: 1,
  },
  preventiveItem: {
    flexDirection: "row",
    alignItems: "flex-start",
    gap: 12,
    marginBottom: 12,
  },
  preventiveText: {
    flex: 1,
    fontSize: 14,
    color: "#333",
    lineHeight: 20,
  },
  actionButtons: {
    marginHorizontal: 20,
    gap: 12,
  },
  primaryActionBtn: {
    backgroundColor: "#00C853",
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    paddingVertical: 16,
    borderRadius: 16,
    gap: 10,
    shadowColor: "#00C853",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 5,
  },
  primaryActionText: {
    fontSize: 16,
    fontWeight: "700",
    color: "#fff",
  },
  secondaryActionBtn: {
    backgroundColor: "#fff",
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    paddingVertical: 16,
    borderRadius: 16,
    borderWidth: 2,
    borderColor: "#00C853",
    gap: 10,
  },
  secondaryActionText: {
    fontSize: 16,
    fontWeight: "700",
    color: "#00C853",
  },
  bottomNav: {
    position: "absolute",
    bottom: 0,
    left: 0,
    right: 0,
    height: 80,
    backgroundColor: "#fff",
    flexDirection: "row",
    justifyContent: "space-around",
    alignItems: "center",
    paddingBottom: 10,
    borderTopLeftRadius: 28,
    borderTopRightRadius: 28,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: -4 },
    shadowOpacity: 0.1,
    shadowRadius: 16,
    elevation: 10,
  },
  navItem: {
    alignItems: "center",
    justifyContent: "center",
    paddingVertical: 8,
  },
  navText: {
    fontSize: 11,
    color: "#999",
    marginTop: 4,
    fontWeight: "500",
  },
  navTextActive: {
    fontSize: 11,
    color: "#00C853",
    marginTop: 4,
    fontWeight: "600",
  },
  addButton: {
    width: 60,
    height: 60,
    borderRadius: 30,
    backgroundColor: "#00C853",
    justifyContent: "center",
    alignItems: "center",
    marginBottom: 30,
    shadowColor: "#00C853",
    shadowOffset: { width: 0, height: 6 },
    shadowOpacity: 0.35,
    shadowRadius: 10,
    elevation: 10,
  },
});
