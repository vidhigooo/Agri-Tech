import { Ionicons } from "@expo/vector-icons";
import { ResizeMode, Video } from "expo-av";
import { useRef, useState } from "react";

import {
  Dimensions,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";

const { width, height } = Dimensions.get("window");

export default function LoginScreen() {
  const videoRef = useRef<Video>(null);

  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [loading, setLoading] = useState(false);
  const [apiMessage, setApiMessage] = useState("");
  const [error, setError] = useState("");

  const callBackend = async () => {
  try {
    setLoading(true);
    setError("");
    setApiMessage("");

    console.log("Attempting to connect to backend with:", {
      firstName,
      lastName,
      phoneNumber,
    });

    const backendUrl = "https://unliftable-cheryll-snider.ngrok-free.dev/";
    
    console.log("Connecting to backend at:", backendUrl);

    // Explicit fetch with proper headers to bypass ngrok browser warning
    const response = await fetch(backendUrl, {
      method: "GET",
      headers: {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "ngrok-skip-browser-warning": "true",
      },
      cache: "no-store",
    });

    const data = await response.json();

    if (response.ok) {
      setApiMessage(
        `Connected to ${data.message || "Plant Disease Classifier API"}`
      );
      // OPTIONAL: navigate after success
      // router.replace("/(tabs)");
    } else {
      setError(data.error || "Login failed");
    }
  } catch (err) {
    console.error(err);
    setError("Failed to connect to backend");
  } finally {
    setLoading(false);
  }
};

  return (
    <View style={styles.container}>
      {/* Background Video */}
      <Video
        ref={videoRef}
        source={require("../assets/agri.mp4")}
        style={styles.backgroundVideo}
        resizeMode={ResizeMode.COVER}
        shouldPlay
        isMuted
        onPlaybackStatusUpdate={(status) => {
          if (!status.isLoaded) return;
          if (status.didJustFinish) {
            videoRef.current?.replayAsync();
          }
        }}
      />

      {/* Dark Overlay */}
      <View style={styles.overlay} />

      {/* Content */}
      <View style={styles.content}>
        <View style={styles.iconCircle}>
          <Ionicons name="leaf" size={28} color="#00E676" />
        </View>

        <Text style={styles.title}>Welcome, Farmer</Text>
        <Text style={styles.subtitle}>
          Log in to manage your crops and view real-time data.
        </Text>

        <View style={styles.row}>
          <TextInput
            placeholder="First Name"
            placeholderTextColor="#666"
            style={styles.inputHalf}
            value={firstName}
            onChangeText={setFirstName}
          />
          <TextInput
            placeholder="Last Name"
            placeholderTextColor="#666"
            style={styles.inputHalf}
            value={lastName}
            onChangeText={setLastName}
          />
        </View>

        <TextInput
          placeholder="Phone Number"
          placeholderTextColor="#666"
          keyboardType="phone-pad"
          style={styles.inputFull}
          value={phoneNumber}
          onChangeText={setPhoneNumber}
        />

        <TouchableOpacity
          style={styles.button}
          onPress={callBackend}
          disabled={loading}
        >
          <Text style={styles.buttonText}>
            {loading ? "Connecting..." : "Continue"}
          </Text>
          {!loading && (
            <Ionicons name="arrow-forward" size={20} color="#000" />
          )}
        </TouchableOpacity>

        {apiMessage ? (
          <Text style={styles.successText}>{apiMessage}</Text>
        ) : null}

        {error ? (
          <Text style={styles.errorText}>{error}</Text>
        ) : null}

        <View style={styles.footer}>
          <Text style={styles.footerText}>Help Center</Text>
          <Text style={styles.dot}>•</Text>
          <Text style={styles.footerText}>Privacy Policy</Text>
        </View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  backgroundVideo: {
    width,
    height,
    position: "absolute",
  },
  overlay: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: "rgba(0,0,0,0.45)",
  },
  content: {
    flex: 1,
    justifyContent: "center",
    paddingHorizontal: 24,
  },
  iconCircle: {
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: "rgba(0,0,0,0.6)",
    alignItems: "center",
    justifyContent: "center",
    marginBottom: 20,
  },
  title: {
    color: "#fff",
    fontSize: 28,
    fontWeight: "bold",
  },
  subtitle: {
    color: "#ddd",
    marginTop: 6,
    marginBottom: 24,
  },
  row: {
    flexDirection: "row",
    gap: 10,
  },
  inputHalf: {
    flex: 1,
    backgroundColor: "#fff",
    borderRadius: 10,
    padding: 14,
    marginBottom: 12,
  },
  inputFull: {
    backgroundColor: "#fff",
    borderRadius: 10,
    padding: 14,
    marginBottom: 18,
  },
  button: {
    backgroundColor: "#00E676",
    borderRadius: 14,
    padding: 16,
    flexDirection: "row",
    justifyContent: "center",
    alignItems: "center",
    gap: 8,
  },
  buttonText: {
    fontWeight: "bold",
    fontSize: 16,
  },
  successText: {
    color: "#00E676",
    textAlign: "center",
    marginTop: 16,
    fontWeight: "bold",
  },
  errorText: {
    color: "#ff5252",
    textAlign: "center",
    marginTop: 16,
  },
  footer: {
    flexDirection: "row",
    justifyContent: "center",
    marginTop: 20,
    gap: 6,
  },
  footerText: {
    color: "#ccc",
    fontSize: 12,
  },
  dot: {
    color: "#ccc",
  },
});