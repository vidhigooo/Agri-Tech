import {
    Dimensions,
    Image,
    ScrollView,
    StyleSheet,
    Text,
    TouchableOpacity,
    View,
} from "react-native";
import { BarChart } from "react-native-chart-kit";
import Icon from "react-native-vector-icons/MaterialCommunityIcons";

const screenWidth = Dimensions.get("window").width;

const Dashboard = () => {
  return (
    <View style={styles.container}>
      <ScrollView showsVerticalScrollIndicator={false}>
        {/* Header */}
        <View style={styles.header}>
          <View style={styles.profileRow}>
            <View style={styles.avatarContainer}>
              <Image
                source={{ uri: "https://i.pravatar.cc/100" }}
                style={styles.avatar}
              />
            </View>
            <View>
              <Text style={styles.welcome}>WELCOME BACK</Text>
              <Text style={styles.name}>Farmer Vivel</Text>
            </View>
          </View>
          <TouchableOpacity style={styles.notificationButton}>
            <Icon name="bell-outline" size={24} color="#1a1a1a" />
          </TouchableOpacity>
        </View>

        {/* Field Conditions */}
        <Text style={styles.sectionTitle}>Field Conditions</Text>
        <View style={styles.cardRow}>
          <View style={[styles.infoCard, styles.temperatureCard]}>
            <View style={styles.iconCircle}>
              <Icon name="thermometer" size={24} color="#FF6B4A" />
            </View>
            <Text style={styles.weatherLabel}>Sunny</Text>
            <Text style={styles.cardLabel}>Temperature</Text>
            <Text style={styles.cardValue}>24°C</Text>
          </View>

          <View style={[styles.infoCard, styles.humidityCard]}>
            <View style={[styles.iconCircle, styles.humidityIconCircle]}>
              <Icon name="water" size={24} color="#4A90E2" />
            </View>
            <Text style={styles.weatherLabel}>Normal</Text>
            <Text style={styles.cardLabel}>Humidity</Text>
            <Text style={styles.cardValue}>65%</Text>
          </View>
        </View>

        {/* Current Crops */}
        <View style={styles.sectionHeader}>
          <Text style={styles.sectionTitle}>Current Crops</Text>
          <TouchableOpacity>
            <Text style={styles.link}>See all</Text>
          </TouchableOpacity>
        </View>

        <ScrollView 
          horizontal 
          showsHorizontalScrollIndicator={false}
          style={styles.cropScrollView}
          contentContainerStyle={styles.cropScrollContent}
        >
          <View style={styles.cropCard}>
            <Image
              source={{
                uri: "https://images.unsplash.com/photo-1605000797499-95a51c5269ae",
              }}
              style={styles.cropImage}
            />
            <View style={styles.cropBadge}>
              <Text style={styles.cropBadgeText}>Vegetative</Text>
            </View>
            <View style={styles.cropInfo}>
              <View style={styles.cropHeader}>
                <Text style={styles.cropName}>Corn Field A</Text>
                <TouchableOpacity>
                  <Icon name="dots-vertical" size={20} color="#999" />
                </TouchableOpacity>
              </View>
              <View style={styles.cropDetail}>
                <Icon name="calendar-blank" size={14} color="#999" />
                <Text style={styles.cropMeta}>Planted 4 weeks ago</Text>
              </View>
              <View style={styles.wateringRow}>
                <View style={styles.wateringInfo}>
                  <Icon name="water-outline" size={16} color="#00C853" />
                  <Text style={styles.wateringText}>Water today</Text>
                </View>
                <View style={styles.wateringCheck}>
                  <Icon name="check" size={16} color="#00C853" />
                </View>
              </View>
            </View>
          </View>

          <View style={styles.cropCard}>
            <Image
              source={{
                uri: "https://images.unsplash.com/photo-1592841200221-a6898f307baa",
              }}
              style={styles.cropImage}
            />
            <View style={styles.cropBadge}>
              <Text style={styles.cropBadgeText}>Vegetative</Text>
            </View>
            <View style={styles.cropInfo}>
              <View style={styles.cropHeader}>
                <Text style={styles.cropName}>Tomato Field B</Text>
                <TouchableOpacity>
                  <Icon name="dots-vertical" size={20} color="#999" />
                </TouchableOpacity>
              </View>
              <View style={styles.cropDetail}>
                <Icon name="calendar-blank" size={14} color="#999" />
                <Text style={styles.cropMeta}>Planted 3 weeks ago</Text>
              </View>
              <View style={styles.wateringRow}>
                <View style={styles.wateringInfo}>
                  <Icon name="check-circle" size={16} color="#00C853" />
                  <Text style={styles.wateringTextDone}>Watered</Text>
                </View>
              </View>
            </View>
          </View>
        </ScrollView>

        {/* Soil Moisture Trends */}
        <Text style={styles.sectionTitle}>Soil Moisture Trends</Text>
        <View style={styles.graphCard}>
          <BarChart
            data={{
              labels: ["M", "T", "W", "T", "F", "S", "S"],
              datasets: [{ data: [55, 60, 58, 62, 64, 61, 59] }],
            }}
            width={screenWidth - 64}
            height={200}
            chartConfig={{
              backgroundGradientFrom: "#fff",
              backgroundGradientTo: "#fff",
              decimalPlaces: 0,
              fillShadowGradient: "#00C853",
              fillShadowGradientOpacity: 0.3,
              color: () => "#00C853",
              barPercentage: 0.7,
              propsForLabels: {
                fontSize: 12,
                fontWeight: "500",
              },
            }}
            withInnerLines={false}
            fromZero
            style={{ marginLeft: -16 }}
          />

          <View style={styles.graphFooter}>
            <Text style={styles.graphText}>Avg Moisture: <Text style={styles.graphValue}>62%</Text></Text>
            <View style={styles.legend}>
              <View style={styles.dot} />
              <Text style={styles.legendText}>Optimal Range</Text>
            </View>
          </View>
        </View>

        {/* Recommendations */}
        <Text style={styles.sectionTitle}>Recommendations</Text>

        <TouchableOpacity style={styles.alertCard}>
          <View style={[styles.alertIcon, styles.pestAlert]}>
            <Icon name="bug" size={24} color="#00C853" />
          </View>
          <View style={styles.alertText}>
            <Text style={styles.alertTitle}>Pest Alert: Aphids</Text>
            <Text style={styles.alertDesc}>
              High risk of aphids in the tomato patch due to humidity. Consider organic neem oil spray.
            </Text>
          </View>
          <Icon name="chevron-right" size={20} color="#ccc" />
        </TouchableOpacity>

        <TouchableOpacity style={styles.alertCard}>
          <View style={[styles.alertIcon, styles.heatAlert]}>
            <Icon name="white-balance-sunny" size={24} color="#FF6B4A" />
          </View>
          <View style={styles.alertText}>
            <Text style={styles.alertTitle}>Heat Wave Expected</Text>
            <Text style={styles.alertDesc}>
              Temperatures rising to 32°C on Friday. Schedule extra irrigation for leafy greens.
            </Text>
          </View>
          <Icon name="chevron-right" size={20} color="#ccc" />
        </TouchableOpacity>

        <View style={{ height: 100 }} />
      </ScrollView>

      {/* Bottom Nav */}
      <View style={styles.bottomNav}>
        <TouchableOpacity style={styles.navItem}>
          <Icon name="home" size={26} color="#00C853" />
          <Text style={styles.navTextActive}>Home</Text>
        </TouchableOpacity>
        
        <TouchableOpacity style={styles.navItem}>
          <Icon name="sprout" size={26} color="#999" />
          <Text style={styles.navText}>Crops</Text>
        </TouchableOpacity>
        
        <TouchableOpacity style={styles.addButton}>
          <Icon name="plus" size={32} color="#fff" />
        </TouchableOpacity>
        
        <TouchableOpacity style={styles.navItem}>
          <Icon name="chart-bar" size={26} color="#999" />
          <Text style={styles.navText}>Stats</Text>
        </TouchableOpacity>
        
        <TouchableOpacity style={styles.navItem}>
          <Icon name="cog-outline" size={26} color="#999" />
          <Text style={styles.navText}>Settings</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
};

export default Dashboard;

const styles = StyleSheet.create({
  container: { 
    flex: 1, 
    backgroundColor: "#F5F7F5" 
  },

  header: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    paddingHorizontal: 20,
    paddingTop: 50,
    paddingBottom: 20,
    backgroundColor: "#F5F7F5",
  },
  profileRow: { 
    flexDirection: "row", 
    alignItems: "center" 
  },
  avatarContainer: {
    padding: 3,
    backgroundColor: "#00C853",
    borderRadius: 28,
    marginRight: 12,
  },
  avatar: { 
    width: 48, 
    height: 48, 
    borderRadius: 24,
  },
  welcome: { 
    fontSize: 11, 
    color: "#999",
    fontWeight: "500",
    letterSpacing: 0.5,
  },
  name: { 
    fontSize: 20, 
    fontWeight: "700",
    color: "#1a1a1a",
    marginTop: 2,
  },
  notificationButton: {
    padding: 8,
  },

  sectionTitle: {
    fontSize: 20,
    fontWeight: "700",
    marginHorizontal: 20,
    marginTop: 24,
    marginBottom: 16,
    color: "#1a1a1a",
  },

  cardRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    marginHorizontal: 20,
    gap: 12,
  },
  infoCard: {
    backgroundColor: "#fff",
    flex: 1,
    padding: 20,
    borderRadius: 20,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 8,
    elevation: 2,
  },
  temperatureCard: {
    backgroundColor: "#FFF5F2",
  },
  humidityCard: {
    backgroundColor: "#F0F7FF",
  },
  iconCircle: {
    width: 48,
    height: 48,
    borderRadius: 24,
    backgroundColor: "#FFE8E0",
    justifyContent: "center",
    alignItems: "center",
    marginBottom: 8,
  },
  humidityIconCircle: {
    backgroundColor: "#E3F2FD",
  },
  weatherLabel: {
    fontSize: 13,
    color: "#666",
    marginBottom: 12,
    fontWeight: "500",
  },
  cardLabel: { 
    fontSize: 13, 
    color: "#666",
    marginBottom: 4,
    fontWeight: "500",
  },
  cardValue: { 
    fontSize: 28, 
    fontWeight: "700",
    color: "#1a1a1a",
  },

  sectionHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    marginHorizontal: 20,
    alignItems: "center",
    marginTop: 24,
    marginBottom: 16,
  },
  link: { 
    color: "#00C853", 
    fontWeight: "600",
    fontSize: 15,
  },

  cropScrollView: {
    marginBottom: 8,
  },
  cropScrollContent: {
    paddingHorizontal: 20,
    gap: 16,
  },
  cropCard: {
    backgroundColor: "#fff",
    borderRadius: 20,
    width: 300,
    marginRight: 16,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 8,
    elevation: 2,
    overflow: "hidden",
  },
  cropImage: {
    width: "100%",
    height: 160,
  },
  cropBadge: {
    position: "absolute",
    top: 12,
    right: 12,
    backgroundColor: "rgba(0, 0, 0, 0.7)",
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 12,
  },
  cropBadgeText: {
    color: "#fff",
    fontSize: 12,
    fontWeight: "600",
  },
  cropInfo: { 
    padding: 16,
  },
  cropHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 12,
  },
  cropName: { 
    fontSize: 18, 
    fontWeight: "700",
    color: "#1a1a1a",
  },
  cropDetail: {
    flexDirection: "row",
    alignItems: "center",
    marginBottom: 12,
    gap: 6,
  },
  cropMeta: { 
    fontSize: 13, 
    color: "#999",
    fontWeight: "500",
  },
  wateringRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    backgroundColor: "#F0FFF4",
    padding: 12,
    borderRadius: 12,
    marginTop: 4,
  },
  wateringInfo: {
    flexDirection: "row",
    alignItems: "center",
    gap: 8,
  },
  wateringText: {
    fontSize: 14,
    color: "#00C853",
    fontWeight: "600",
  },
  wateringTextDone: {
    fontSize: 14,
    color: "#00C853",
    fontWeight: "600",
  },
  wateringCheck: {
    width: 32,
    height: 32,
    borderRadius: 16,
    backgroundColor: "#E8F5E9",
    justifyContent: "center",
    alignItems: "center",
  },

  graphCard: {
    backgroundColor: "#fff",
    marginHorizontal: 20,
    padding: 20,
    borderRadius: 20,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 8,
    elevation: 2,
  },
  graphFooter: {
    flexDirection: "row",
    justifyContent: "space-between",
    marginTop: 16,
    paddingTop: 16,
    borderTopWidth: 1,
    borderTopColor: "#f0f0f0",
  },
  graphText: { 
    fontSize: 14,
    color: "#666",
    fontWeight: "500",
  },
  graphValue: {
    fontWeight: "700",
    color: "#1a1a1a",
  },
  legend: { 
    flexDirection: "row", 
    alignItems: "center",
    gap: 6,
  },
  dot: {
    width: 10,
    height: 10,
    backgroundColor: "#00C853",
    borderRadius: 5,
  },
  legendText: { 
    fontSize: 13, 
    color: "#666",
    fontWeight: "500",
  },

  alertCard: {
    backgroundColor: "#fff",
    marginHorizontal: 20,
    marginBottom: 12,
    padding: 16,
    borderRadius: 20,
    flexDirection: "row",
    alignItems: "center",
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 8,
    elevation: 2,
  },
  alertIcon: {
    width: 48,
    height: 48,
    borderRadius: 24,
    justifyContent: "center",
    alignItems: "center",
    marginRight: 12,
  },
  pestAlert: {
    backgroundColor: "#E8F5E9",
  },
  heatAlert: {
    backgroundColor: "#FFF3E0",
  },
  alertText: { 
    flex: 1,
    paddingRight: 8,
  },
  alertTitle: { 
    fontSize: 16, 
    fontWeight: "700",
    color: "#1a1a1a",
    marginBottom: 4,
  },
  alertDesc: { 
    fontSize: 13, 
    color: "#666",
    lineHeight: 18,
    fontWeight: "500",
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
    borderTopLeftRadius: 24,
    borderTopRightRadius: 24,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: -2 },
    shadowOpacity: 0.1,
    shadowRadius: 12,
    elevation: 8,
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
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 8,
  },
});
