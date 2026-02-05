import { StyleSheet, Text, View } from "react-native";

export default function HomeScreen() {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>🌾 Farmer Dashboard</Text>

      <Text style={styles.subtitle}>
        Welcome! You have successfully logged in.
      </Text>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Current Crop</Text>
        <Text style={styles.cardText}>Rice</Text>
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Weather</Text>
        <Text style={styles.cardText}>Sunny • 30°C</Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#F5F5F5",
    padding: 20,
    justifyContent: "center",
  },
  title: {
    fontSize: 26,
    fontWeight: "bold",
    marginBottom: 10,
  },
  subtitle: {
    fontSize: 16,
    color: "#666",
    marginBottom: 30,
  },
  card: {
    backgroundColor: "#fff",
    padding: 16,
    borderRadius: 12,
    marginBottom: 16,
    elevation: 3,
  },
  cardTitle: {
    fontSize: 14,
    color: "#888",
  },
  cardText: {
    fontSize: 18,
    fontWeight: "600",
    marginTop: 4,
  },
});
