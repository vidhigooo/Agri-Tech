import { useNavigation } from "@react-navigation/native";
import { router } from "expo-router";
import {
    Dimensions,
    Image,
    ScrollView,
    StyleSheet,
    Text,
    TouchableOpacity,
    View,
} from "react-native";
import Icon from "react-native-vector-icons/MaterialCommunityIcons";

 const BAR_MAX_HEIGHT = 100;

const screenWidth = Dimensions.get("window").width;

const Dashboard = () => {
  const navigation = useNavigation(); // Add navigation hook

  return (
    <View style={styles.container}>
      <ScrollView showsVerticalScrollIndicator={false}>
        {/* Header */}
        <View style={styles.header}>
          <View style={styles.profileRow}>
            <View style={styles.avatarContainer}>
              <Image
                source={{ uri: "https://imgs.search.brave.com/RqMfuFkyt7o0X-jM21-NqaLpoS1gnEs0ttd_kEMcVWw/rs:fit:500:0:1:0/g:ce/aHR0cHM6Ly9zdGF0/aWMudmVjdGVlenku/Y29tL3N5c3RlbS9y/ZXNvdXJjZXMvdGh1/bWJuYWlscy8wNTMv/NzM1LzI0MC9zbWFs/bC9zZW5pb3ItaW5k/aWFuLWZhcm1lci13/b3JraW5nLXdpdGgt/YS10cmFjdG9yLWlu/LWFuLWFncmljdWx0/dXJhbC1maWVsZC1k/ZW1vbnN0cmF0aW5n/LXRyYWRpdGlvbmFs/LWZhcm1pbmctdGVj/aG5pcXVlcy1waG90/by5qcGVn" }}
                style={styles.avatar}
              />
            </View>
            <View>
              <Text style={styles.welcome}>WELCOME BACK</Text>
              <Text style={styles.name}>Farmer Vivek</Text>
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

        
        {/* Soil Moisture Trends */}

<Text style={styles.sectionTitle}>Soil Moisture Trends</Text>

<View style={styles.moistureCard}>
  <View style={styles.barRow}>
    {[
      { day: "M", value: 40 },
      { day: "T", value: 55 },
      { day: "W", value: 50 },
      { day: "T", value: 70, active: true },
      { day: "F", value: 60 },
      { day: "S", value: 52 },
      { day: "S", value: 48 },
    ].map((item, index) => (
      <View key={index} style={styles.barItem}>
        <View style={styles.barTrack}>
          <View
            style={[
              styles.bar,
              {
                height: (item.value / 100) * BAR_MAX_HEIGHT,
                backgroundColor: item.active ? "#00C853" : "#C8F0D2",
              },
            ]}
          />
        </View>
        <Text style={styles.barLabel}>{item.day}</Text>
      </View>
    ))}
  </View>

  <View style={styles.moistureFooter}>
    <Text style={styles.moistureAvg}>Avg Moisture: 62%</Text>
    <View style={styles.optimalRow}>
      <View style={styles.optimalDot} />
      <Text style={styles.optimalText}>Optimal Range</Text>
    </View>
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
          {/* Corn Field Card */}
          <View style={styles.cropCard}>
            <Image
              source={{
                uri: "https://imgs.search.brave.com/D6fth1arMwozREPfyShYw8Co9i2YXjJVjucjFocd6gQ/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9tZWRp/YS5nZXR0eWltYWdl/cy5jb20vaWQvNTIw/NjkzNzA4L3Bob3Rv/L21vbnNvb24tYW5k/LXBhZGR5LXJpY2Ut/ZmllbGRzLWluLWNo/ZXF1ZXJlZC1wYXR0/ZXJuLXJhaWdhZGgt/ZGlzdHJpY3QtbWFo/YXJhc2h0cmEtaW5k/aWEuanBnP3M9NjEy/eDYxMiZ3PTAmaz0y/MCZjPUJKSlhCNVRj/RVhfMFQ4dk1CclpO/a0NVdENqQS10dE9W/UlZRakJjNGtkbEU9",
              }}
              style={styles.cropImage}
            />
            <View style={styles.cropGradient} />
            <View style={styles.cropBadge}>
              <Text style={styles.cropBadgeText}>Vegetative</Text>
            </View>
            <View style={styles.cropInfo}>
              <View style={styles.cropHeader}>
                <Text style={styles.cropName}>Rice Field A</Text>
                <TouchableOpacity style={styles.menuButton}>
                  <Icon name="dots-vertical" size={20} color="#666" />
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

          {/* Tomato Field Card */}
          <View style={styles.cropCard}>
            <Image
              source={{
                uri: "https://imgs.search.brave.com/yIJlUrdbxDaWHhvbprajrR4pX08RkDbstLQqSb_6Z1Q/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9tZWRp/YS5pc3RvY2twaG90/by5jb20vaWQvMjE2/Njg5OTM5OC9waG90/by9maWVsZC1vZi1z/dWdhcmNhbmUtaXMt/c2hvd24td2l0aC1h/LWJsdWUtc2t5LWlu/LXRoZS1iYWNrZ3Jv/dW5kLmpwZz9zPTYx/Mng2MTImdz0wJms9/MjAmYz1PSnhodnln/WEk1NFR6ODF4dmNm/eVZnMGx2VVdfb0Vf/WEExQnBVU0FmanE4/PQ",
              }}
              style={styles.cropImage}
            />
            <View style={styles.cropGradient} />
            <View style={styles.cropBadge}>
              <Text style={styles.cropBadgeText}>Flowering</Text>
            </View>
            <View style={styles.cropInfo}>
              <View style={styles.cropHeader}>
                <Text style={styles.cropName}>Sugarcane Field</Text>
                <TouchableOpacity style={styles.menuButton}>
                  <Icon name="dots-vertical" size={20} color="#666" />
                </TouchableOpacity>
              </View>
              <View style={styles.cropDetail}>
                <Icon name="calendar-blank" size={14} color="#999" />
                <Text style={styles.cropMeta}>Planted 6 weeks ago</Text>
              </View>
              <View style={[styles.wateringRow, styles.wateringRowDone]}>
                <View style={styles.wateringInfo}>
                  <Icon name="check-circle" size={16} color="#00C853" />
                  <Text style={styles.wateringTextDone}>Watered today</Text>
                </View>
              </View>
            </View>
          </View>

          {/* Wheat Field Card */}
          <View style={styles.cropCard}>
            <Image
              source={{
                uri: "https://images.openai.com/static-rsc-3/Zb9N-X3ESj7ucAjhGutiOkwc-RLpcjsIjKNJF3ekg3S4BThrM8l9tirRLWH5nI0TR5yycbLIpgBSL68s6_JiKUeDb14LcsR0kh37HQwlV3k?purpose=inline",
              }}
              style={styles.cropImage}
            />
            <View style={styles.cropGradient} />
            <View style={styles.cropBadge}>
              <Text style={styles.cropBadgeText}>Maturing</Text>
            </View>
            <View style={styles.cropInfo}>
              <View style={styles.cropHeader}>
                <Text style={styles.cropName}>Wheat Field</Text>
                <TouchableOpacity style={styles.menuButton}>
                  <Icon name="dots-vertical" size={20} color="#666" />
                </TouchableOpacity>
              </View>
              <View style={styles.cropDetail}>
                <Icon name="calendar-blank" size={14} color="#999" />
                <Text style={styles.cropMeta}>Planted 10 weeks ago</Text>
              </View>
              <View style={[styles.wateringRow, styles.wateringRowScheduled]}>
                <View style={styles.wateringInfo}>
                  <Icon name="clock-outline" size={16} color="#FF9800" />
                  <Text style={styles.wateringTextScheduled}>Tomorrow 6 AM</Text>
                </View>
              </View>
            </View>
          </View>
       

        {/* Wheat Field Card */}
          <View style={styles.cropCard}>
            <Image
              source={{
                uri: "https://kj1bcdn.b-cdn.net/media/41980/toor-dal.jpg",
              }}
              style={styles.cropImage}
            />
            <View style={styles.cropGradient} />
            <View style={styles.cropBadge}>
              <Text style={styles.cropBadgeText}>Maturing</Text>
            </View>
            <View style={styles.cropInfo}>
              <View style={styles.cropHeader}>
                <Text style={styles.cropName}>Tur Field</Text>
                <TouchableOpacity style={styles.menuButton}>
                  <Icon name="dots-vertical" size={20} color="#666" />
                </TouchableOpacity>
              </View>
              <View style={styles.cropDetail}>
                <Icon name="calendar-blank" size={14} color="#999" />
                <Text style={styles.cropMeta}>Planted 10 weeks ago</Text>
              </View>
              <View style={[styles.wateringRow, styles.wateringRowScheduled]}>
                <View style={styles.wateringInfo}>
                  <Icon name="clock-outline" size={16} color="#FF9800" />
                  <Text style={styles.wateringTextScheduled}>Tomorrow 6 AM</Text>
                </View>
              </View>
            </View>
          </View>
        </ScrollView>

        {/* Recommendations */}
        <Text style={styles.sectionTitle}>Recommendations</Text>

        <TouchableOpacity style={styles.alertCard}>
          <View style={[styles.alertIcon, styles.pestAlert]}>
            <Icon name="bug" size={24} color="#00C853" />
          </View>
          <View style={styles.alertText}>
            <Text style={styles.alertTitle}>Pest Alert: Aphids</Text>
            <Text style={styles.alertDesc}>
              High risk of aphids in the wheat patch due to humidity. Consider organic neem oil spray.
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

        <TouchableOpacity style={styles.alertCard}>
          <View style={[styles.alertIcon, styles.fertilizerAlert]}>
            <Icon name="flask" size={24} color="#9C27B0" />
          </View>
          <View style={styles.alertText}>
            <Text style={styles.alertTitle}>Fertilizer Reminder</Text>
            <Text style={styles.alertDesc}>
              Rice Field A ready for nitrogen boost. Apply 40kg NPK 12-6-8 this week.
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
        
        <TouchableOpacity
  style={styles.addButton}
  onPress={() => router.push("/plantdiseases")}
>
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
    backgroundColor: "#F8FAF8" 
  },

    moistureCard: {
    backgroundColor: "#F3FBF5",
    marginHorizontal: 20,
    paddingVertical: 20,
    paddingHorizontal: 16,
    borderRadius: 20,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 8,
    elevation: 3,
    },

    barRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "flex-end",
    height: 120,
    marginBottom: 20,
    },

    barItem: {
    alignItems: "center",
    flex: 1,
    },

    bar: {
    width: 18,
    borderRadius: 10,
    },

    barLabel: {
    marginTop: 8,
    fontSize: 12,
    color: "#7D8F7C",
    fontWeight: "600",
    },

    moistureFooter: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    },

    moistureAvg: {
    fontSize: 14,
    fontWeight: "700",
    color: "#1a1a1a",
    },

    optimalRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
    },

    optimalDot: {
    width: 10,
    height: 10,
    borderRadius: 5,
    backgroundColor: "#00C853",
    },

    optimalText: {
    fontSize: 13,
    color: "#666",
    fontWeight: "500",
    },

    header: {
        flexDirection: "row",
        justifyContent: "space-between",
        alignItems: "center",
        paddingHorizontal: 20,
        paddingTop: 50,
        paddingBottom: 20,
        backgroundColor: "#F8FAF8",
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
        shadowColor: "#00C853",
        shadowOffset: { width: 0, height: 2 },
        shadowOpacity: 0.2,
        shadowRadius: 4,
        elevation: 3,
    },
    avatar: { 
        width: 48, 
        height: 48, 
        borderRadius: 24,
    },
    welcome: { 
        fontSize: 11, 
        color: "#7D8F7C",
        fontWeight: "600",
        letterSpacing: 0.8,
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
    shadowOpacity: 0.06,
    shadowRadius: 10,
    elevation: 3,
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

  barTrack: {
  height: "100%",
  width: 18,
  justifyContent: "flex-end", // THIS is the key
  alignItems: "center",
},

    bar: {
    width: 18,
    borderRadius: 10,
    },


  graphCard: {
    backgroundColor: "#fff",
    marginHorizontal: 20,
    padding: 20,
    borderRadius: 20,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 10,
    elevation: 3,
  },
  graphFooter: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginTop: 16,
    paddingTop: 16,
    borderTopWidth: 1,
    borderTopColor: "#f0f0f0",
  },
  graphLabel: {
    fontSize: 13,
    color: "#999",
    fontWeight: "500",
    marginBottom: 4,
  },
  graphValue: {
    fontSize: 24,
    fontWeight: "700",
    color: "#00C853",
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
  },
  cropCard: {
    backgroundColor: "#fff",
    borderRadius: 24,
    width: 310,
    marginRight: 16,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.08,
    shadowRadius: 12,
    elevation: 5,
    overflow: "hidden",
  },
  cropImage: {
    width: "100%",
    height: 180,
    resizeMode: "cover",
  },
  cropGradient: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    height: 180,
    backgroundColor: "rgba(0, 0, 0, 0.1)",
  },
  cropBadge: {
  position: "absolute",
  top: 16,
  right: 16,
  backgroundColor: "rgba(0, 200, 83, 0.9)",
  paddingHorizontal: 14,
  paddingVertical: 7,
  borderRadius: 20,
},

  cropBadgeText: {
    color: "#fff",
    fontSize: 12,
    fontWeight: "700",
    letterSpacing: 0.3,
  },
  cropInfo: { 
    padding: 18,
  },
  cropHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 12,
  },
  cropName: { 
    fontSize: 19, 
    fontWeight: "700",
    color: "#1a1a1a",
  },
  menuButton: {
    padding: 4,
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
    borderRadius: 14,
    marginTop: 4,
  },
  wateringRowDone: {
    backgroundColor: "#E8F5E9",
  },
  wateringRowScheduled: {
    backgroundColor: "#FFF8E1",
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
  wateringTextScheduled: {
    fontSize: 14,
    color: "#F57C00",
    fontWeight: "600",
  },
  wateringCheck: {
    width: 32,
    height: 32,
    borderRadius: 16,
    backgroundColor: "#C8E6C9",
    justifyContent: "center",
    alignItems: "center",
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
    shadowOpacity: 0.06,
    shadowRadius: 10,
    elevation: 3,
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
  fertilizerAlert: {
    backgroundColor: "#F3E5F5",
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
    borderTopLeftRadius: 28,
    borderTopRightRadius: 28,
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
