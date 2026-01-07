import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  ActivityIndicator,
  Platform,
  Alert,
  Switch,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import * as Location from 'expo-location';
import * as Speech from 'expo-speech';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { Ionicons } from '@expo/vector-icons';

const EXPO_PUBLIC_BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;
const FARMER_ID = 'farmer_001'; // Default farmer ID
const CHECK_INTERVAL = 300000; // 5 minutes

type AlertLevel = 'safe' | 'yellow' | 'red';

interface WeatherData {
  temperature: number;
  humidity: number;
  precipitation: number;
  clouds: number;
  thunderstorm_probability: number;
  wind_speed: number;
  description: string;
}

interface LightningRisk {
  level: AlertLevel;
  message_en: string;
  message_kn: string;
  weather: WeatherData;
  timestamp: string;
}

interface LocationData {
  latitude: number;
  longitude: number;
  address?: string;
}

const translations = {
  en: {
    appTitle: 'Lightning Safe Farmer',
    enableGPS: 'Enable GPS Location',
    selectLanguage: 'Select Language',
    currentLocation: 'Current Location',
    weatherStatus: 'Weather Status',
    lightningRisk: 'Lightning Risk Level',
    temperature: 'Temperature',
    humidity: 'Humidity',
    wind: 'Wind Speed',
    thunderstormProb: 'Thunderstorm Probability',
    testAlert: 'Test Alert System',
    testYellow: 'Simulate Yellow Alert',
    testRed: 'Simulate Red Alert',
    checkNow: 'Check Weather Now',
    locationPermission: 'Location Permission Required',
    locationPermissionMsg: 'Please enable location permission to use this app.',
    locationSaved: 'Location Saved',
    locationSavedMsg: 'Your field location has been saved successfully.',
    autoCheck: 'Auto Check',
    lastCheck: 'Last Check',
    loading: 'Loading...',
  },
  kn: {
    appTitle: 'ಮಿಂಚು ಸುರಕ್ಷಿತ ರೈತ',
    enableGPS: 'GPS ಸ್ಥಳವನ್ನು ಸಕ್ರಿಯಗೊಳಿಸಿ',
    selectLanguage: 'ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ',
    currentLocation: 'ಪ್ರಸ್ತುತ ಸ್ಥಳ',
    weatherStatus: 'ಹವಾಮಾನ ಸ್ಥಿತಿ',
    lightningRisk: 'ಮಿಂಚು ಅಪಾಯ ಮಟ್ಟ',
    temperature: 'ತಾಪಮಾನ',
    humidity: 'ಆರ್ದ್ರತೆ',
    wind: 'ಗಾಳಿಯ ವೇಗ',
    thunderstormProb: 'ಗುಡುಗು ಸಂಭವನೀಯತೆ',
    testAlert: 'ಎಚ್ಚರಿಕೆ ವ್ಯವಸ್ಥೆಯನ್ನು ಪರೀಕ್ಷಿಸಿ',
    testYellow: 'ಹಳದಿ ಎಚ್ಚರಿಕೆಯನ್ನು ಅನುಕರಿಸಿ',
    testRed: 'ಕೆಂಪು ಎಚ್ಚರಿಕೆಯನ್ನು ಅನುಕರಿಸಿ',
    checkNow: 'ಈಗ ಹವಾಮಾನವನ್ನು ಪರಿಶೀಲಿಸಿ',
    locationPermission: 'ಸ್ಥಳ ಅನುಮತಿ ಅಗತ್ಯವಿದೆ',
    locationPermissionMsg: 'ಈ ಅಪ್ಲಿಕೇಶನ್ ಬಳಸಲು ದಯವಿಟ್ಟು ಸ್ಥಳ ಅನುಮತಿಯನ್ನು ಸಕ್ರಿಯಗೊಳಿಸಿ.',
    locationSaved: 'ಸ್ಥಳವನ್ನು ಉಳಿಸಲಾಗಿದೆ',
    locationSavedMsg: 'ನಿಮ್ಮ ಹೊಲದ ಸ್ಥಳವನ್ನು ಯಶಸ್ವಿಯಾಗಿ ಉಳಿಸಲಾಗಿದೆ.',
    autoCheck: 'ಸ್ವಯಂ ಪರಿಶೀಲನೆ',
    lastCheck: 'ಕೊನೆಯ ಪರಿಶೀಲನೆ',
    loading: 'ಲೋಡ್ ಆಗುತ್ತಿದೆ...',
  },
};

export default function Index() {
  const [language, setLanguage] = useState<'en' | 'kn'>('en');
  const [location, setLocation] = useState<LocationData | null>(null);
  const [riskData, setRiskData] = useState<LightningRisk | null>(null);
  const [loading, setLoading] = useState(false);
  const [autoCheck, setAutoCheck] = useState(true);
  const [lastCheckTime, setLastCheckTime] = useState<Date | null>(null);
  const [hasLocationPermission, setHasLocationPermission] = useState(false);

  const t = translations[language];

  // Load saved preferences
  useEffect(() => {
    loadPreferences();
  }, []);

  // Auto-check weather periodically
  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (autoCheck && location) {
      checkWeather();
      interval = setInterval(() => {
        checkWeather();
      }, CHECK_INTERVAL);
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [autoCheck, location]);

  // Play voice alert when risk level changes
  useEffect(() => {
    if (riskData && (riskData.level === 'yellow' || riskData.level === 'red')) {
      playVoiceAlert();
    }
  }, [riskData?.level]);

  const loadPreferences = async () => {
    try {
      const savedLanguage = await AsyncStorage.getItem('language');
      const savedLocation = await AsyncStorage.getItem('location');
      
      if (savedLanguage) {
        setLanguage(savedLanguage as 'en' | 'kn');
      }
      if (savedLocation) {
        setLocation(JSON.parse(savedLocation));
      }
    } catch (error) {
      console.error('Error loading preferences:', error);
    }
  };

  const savePreferences = async (key: string, value: any) => {
    try {
      await AsyncStorage.setItem(key, typeof value === 'string' ? value : JSON.stringify(value));
    } catch (error) {
      console.error('Error saving preferences:', error);
    }
  };

  const requestLocationPermission = async () => {
    try {
      const { status } = await Location.requestForegroundPermissionsAsync();
      if (status !== 'granted') {
        Alert.alert(t.locationPermission, t.locationPermissionMsg);
        return false;
      }
      setHasLocationPermission(true);
      return true;
    } catch (error) {
      console.error('Error requesting location permission:', error);
      return false;
    }
  };

  const enableGPS = async () => {
    setLoading(true);
    try {
      const hasPermission = await requestLocationPermission();
      if (!hasPermission) {
        setLoading(false);
        return;
      }

      const currentLocation = await Location.getCurrentPositionAsync({
        accuracy: Location.Accuracy.Balanced,
      });

      const locationData: LocationData = {
        latitude: currentLocation.coords.latitude,
        longitude: currentLocation.coords.longitude,
      };

      // Get address if possible
      try {
        const addresses = await Location.reverseGeocodeAsync({
          latitude: locationData.latitude,
          longitude: locationData.longitude,
        });
        if (addresses.length > 0) {
          locationData.address = `${addresses[0].city || ''}, ${addresses[0].region || ''}`;
        }
      } catch (error) {
        console.log('Could not get address');
      }

      setLocation(locationData);
      await savePreferences('location', locationData);

      // Save to backend
      await fetch(`${EXPO_PUBLIC_BACKEND_URL}/api/location/save?farmer_id=${FARMER_ID}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ farmer_id: FARMER_ID, location: locationData }),
      });

      Alert.alert(t.locationSaved, t.locationSavedMsg);
      
      // Check weather immediately after getting location
      await checkWeather(locationData);
    } catch (error) {
      console.error('Error getting location:', error);
      Alert.alert('Error', 'Failed to get location. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const checkWeather = async (loc?: LocationData, simulate?: string) => {
    const currentLoc = loc || location;
    if (!currentLoc) return;

    try {
      const simulateParam = simulate ? `&simulate=${simulate}` : '';
      const response = await fetch(
        `${EXPO_PUBLIC_BACKEND_URL}/api/weather/check?latitude=${currentLoc.latitude}&longitude=${currentLoc.longitude}${simulateParam}`
      );
      const data: LightningRisk = await response.json();
      setRiskData(data);
      setLastCheckTime(new Date());

      // Save alert if it's yellow or red
      if (data.level === 'yellow' || data.level === 'red') {
        await fetch(`${EXPO_PUBLIC_BACKEND_URL}/api/alerts/save`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            farmer_id: FARMER_ID,
            alert_level: data.level,
            message_en: data.message_en,
            message_kn: data.message_kn,
            location: currentLoc,
          }),
        });
      }
    } catch (error) {
      console.error('Error checking weather:', error);
    }
  };

  const playVoiceAlert = () => {
    if (!riskData) return;

    const message = language === 'en' ? riskData.message_en : riskData.message_kn;
    Speech.speak(message, {
      language: language === 'en' ? 'en-US' : 'kn-IN',
      pitch: 1.0,
      rate: 0.9,
    });
  };

  const toggleLanguage = async () => {
    const newLang = language === 'en' ? 'kn' : 'en';
    setLanguage(newLang);
    await savePreferences('language', newLang);
  };

  const getAlertColor = (level: AlertLevel) => {
    switch (level) {
      case 'red':
        return '#DC2626';
      case 'yellow':
        return '#F59E0B';
      default:
        return '#10B981';
    }
  };

  const getAlertIcon = (level: AlertLevel) => {
    switch (level) {
      case 'red':
        return 'warning';
      case 'yellow':
        return 'alert-circle';
      default:
        return 'checkmark-circle';
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView contentContainerStyle={styles.scrollContent}>
        {/* Header */}
        <View style={styles.header}>
          <View style={styles.headerRow}>
            <Ionicons name="thunderstorm" size={32} color="#3B82F6" />
            <Text style={styles.title}>{t.appTitle}</Text>
          </View>
          
          {/* Language Toggle */}
          <TouchableOpacity style={styles.languageButton} onPress={toggleLanguage}>
            <Ionicons name="language" size={20} color="#3B82F6" />
            <Text style={styles.languageText}>{language === 'en' ? 'EN' : 'ಕನ್ನಡ'}</Text>
          </TouchableOpacity>
        </View>

        {/* Location Section */}
        {!location ? (
          <View style={styles.section}>
            <TouchableOpacity
              style={[styles.primaryButton, loading && styles.disabledButton]}
              onPress={enableGPS}
              disabled={loading}
            >
              {loading ? (
                <ActivityIndicator color="#fff" />
              ) : (
                <>
                  <Ionicons name="location" size={24} color="#fff" />
                  <Text style={styles.primaryButtonText}>{t.enableGPS}</Text>
                </>
              )}
            </TouchableOpacity>
          </View>
        ) : (
          <>
            {/* Location Info */}
            <View style={styles.card}>
              <View style={styles.cardHeader}>
                <Ionicons name="location-sharp" size={20} color="#3B82F6" />
                <Text style={styles.cardTitle}>{t.currentLocation}</Text>
              </View>
              <Text style={styles.locationText}>
                {location.address || `${location.latitude.toFixed(4)}, ${location.longitude.toFixed(4)}`}
              </Text>
            </View>

            {/* Alert Display */}
            {riskData && (
              <View style={[styles.alertCard, { backgroundColor: getAlertColor(riskData.level) + '15' }]}>
                <View style={[styles.alertHeader, { borderLeftColor: getAlertColor(riskData.level) }]}>
                  <Ionicons name={getAlertIcon(riskData.level)} size={48} color={getAlertColor(riskData.level)} />
                  <View style={styles.alertTextContainer}>
                    <Text style={[styles.alertLevel, { color: getAlertColor(riskData.level) }]}>
                      {riskData.level.toUpperCase()}
                    </Text>
                    <Text style={styles.alertMessage}>
                      {language === 'en' ? riskData.message_en : riskData.message_kn}
                    </Text>
                  </View>
                </View>
              </View>
            )}

            {/* Weather Info */}
            {riskData && (
              <View style={styles.card}>
                <View style={styles.cardHeader}>
                  <Ionicons name="cloud" size={20} color="#3B82F6" />
                  <Text style={styles.cardTitle}>{t.weatherStatus}</Text>
                </View>
                <View style={styles.weatherGrid}>
                  <View style={styles.weatherItem}>
                    <Ionicons name="thermometer" size={24} color="#F59E0B" />
                    <Text style={styles.weatherLabel}>{t.temperature}</Text>
                    <Text style={styles.weatherValue}>{riskData.weather.temperature.toFixed(1)}°C</Text>
                  </View>
                  <View style={styles.weatherItem}>
                    <Ionicons name="water" size={24} color="#3B82F6" />
                    <Text style={styles.weatherLabel}>{t.humidity}</Text>
                    <Text style={styles.weatherValue}>{riskData.weather.humidity.toFixed(0)}%</Text>
                  </View>
                  <View style={styles.weatherItem}>
                    <Ionicons name="speedometer" size={24} color="#10B981" />
                    <Text style={styles.weatherLabel}>{t.wind}</Text>
                    <Text style={styles.weatherValue}>{riskData.weather.wind_speed.toFixed(1)} km/h</Text>
                  </View>
                  <View style={styles.weatherItem}>
                    <Ionicons name="flash" size={24} color="#DC2626" />
                    <Text style={styles.weatherLabel}>{t.thunderstormProb}</Text>
                    <Text style={styles.weatherValue}>{riskData.weather.thunderstorm_probability.toFixed(0)}%</Text>
                  </View>
                </View>
              </View>
            )}

            {/* Controls */}
            <View style={styles.card}>
              <View style={styles.controlRow}>
                <Text style={styles.controlLabel}>{t.autoCheck}</Text>
                <Switch
                  value={autoCheck}
                  onValueChange={setAutoCheck}
                  trackColor={{ false: '#D1D5DB', true: '#93C5FD' }}
                  thumbColor={autoCheck ? '#3B82F6' : '#F3F4F6'}
                />
              </View>
              {lastCheckTime && (
                <Text style={styles.lastCheckText}>
                  {t.lastCheck}: {lastCheckTime.toLocaleTimeString()}
                </Text>
              )}
            </View>

            {/* Check Now Button */}
            <TouchableOpacity
              style={styles.secondaryButton}
              onPress={() => checkWeather()}
            >
              <Ionicons name="refresh" size={20} color="#3B82F6" />
              <Text style={styles.secondaryButtonText}>{t.checkNow}</Text>
            </TouchableOpacity>

            {/* Test Buttons for Demo */}
            <View style={styles.section}>
              <Text style={styles.sectionTitle}>{t.testAlert}</Text>
              <View style={styles.testButtonRow}>
                <TouchableOpacity
                  style={[styles.testButton, { backgroundColor: '#FEF3C7' }]}
                  onPress={() => checkWeather(location, 'yellow')}
                >
                  <Ionicons name="alert-circle" size={20} color="#F59E0B" />
                  <Text style={[styles.testButtonText, { color: '#F59E0B' }]}>{t.testYellow}</Text>
                </TouchableOpacity>
                <TouchableOpacity
                  style={[styles.testButton, { backgroundColor: '#FEE2E2' }]}
                  onPress={() => checkWeather(location, 'red')}
                >
                  <Ionicons name="warning" size={20} color="#DC2626" />
                  <Text style={[styles.testButtonText, { color: '#DC2626' }]}>{t.testRed}</Text>
                </TouchableOpacity>
              </View>
            </View>
          </>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F9FAFB',
  },
  scrollContent: {
    padding: 16,
  },
  header: {
    marginBottom: 24,
  },
  headerRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1F2937',
    marginLeft: 12,
  },
  languageButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#EFF6FF',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
    alignSelf: 'flex-start',
  },
  languageText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#3B82F6',
    marginLeft: 8,
  },
  section: {
    marginBottom: 16,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#6B7280',
    marginBottom: 12,
  },
  card: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 4,
    elevation: 2,
  },
  cardHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  cardTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1F2937',
    marginLeft: 8,
  },
  locationText: {
    fontSize: 14,
    color: '#6B7280',
  },
  alertCard: {
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
  },
  alertHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    borderLeftWidth: 4,
    paddingLeft: 12,
  },
  alertTextContainer: {
    flex: 1,
    marginLeft: 16,
  },
  alertLevel: {
    fontSize: 20,
    fontWeight: 'bold',
    marginBottom: 8,
  },
  alertMessage: {
    fontSize: 16,
    color: '#1F2937',
    lineHeight: 24,
  },
  weatherGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
  },
  weatherItem: {
    width: '48%',
    alignItems: 'center',
    marginBottom: 16,
  },
  weatherLabel: {
    fontSize: 12,
    color: '#6B7280',
    marginTop: 8,
    marginBottom: 4,
  },
  weatherValue: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1F2937',
  },
  controlRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  controlLabel: {
    fontSize: 16,
    color: '#1F2937',
  },
  lastCheckText: {
    fontSize: 12,
    color: '#6B7280',
  },
  primaryButton: {
    backgroundColor: '#3B82F6',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 16,
    borderRadius: 12,
    gap: 8,
  },
  disabledButton: {
    opacity: 0.6,
  },
  primaryButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  secondaryButton: {
    backgroundColor: '#EFF6FF',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 16,
    borderRadius: 12,
    marginBottom: 16,
    gap: 8,
  },
  secondaryButtonText: {
    color: '#3B82F6',
    fontSize: 16,
    fontWeight: '600',
  },
  testButtonRow: {
    flexDirection: 'row',
    gap: 12,
  },
  testButton: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 12,
    borderRadius: 8,
    gap: 8,
  },
  testButtonText: {
    fontSize: 14,
    fontWeight: '600',
  },
});
