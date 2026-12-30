# Telegram Bot - Command: /detect_location
# Platform: Telebot Creator (typ) - https://telebotcreator.com
# Description: Reverse geocodes the user's last saved location (lat/lon)
#              and stores country, state, city for profile display.
# NOTE: No import statements allowed in Telebot Creator.

# ---------------------------------------------------------------------------
# Reverse Geocoding (Location -> Country, State, City)
# ---------------------------------------------------------------------------
def reverse_geocode(lat, lon):
    """
    Tries to detect country, state, city using built-in HTTP client.
    Works in Iran and all countries using OpenStreetMap Nominatim.
    Returns (None, None, None) if external API is not available or fails.
    """
    try:
        http = libs.customHTTP()
        url = "https://nominatim.openstreetmap.org/reverse?lat=" + str(lat) + "&lon=" + str(lon) + "&format=json&zoom=10&accept-language=en"
        response = http.get(url, headers={"User-Agent": "TelegramBot/1.0"})
        
        # Extract text from response safely
        text = ""
        if hasattr(response, 'text'):
            text = response.text
        elif hasattr(response, 'content'):
            text = str(response.content)
        elif isinstance(response, str):
            text = response
        else:
            text = str(response)
        
        if not text or len(text) < 10:
            return None, None, None
        
        data = bf_json(text)
        if not isinstance(data, dict):
            return None, None, None
        
        address = data.get('address', {})
        if not isinstance(address, dict):
            return None, None, None
        
        country = address.get('country')
        state = address.get('state') or address.get('province') or address.get('region')
        city = address.get('city') or address.get('town') or address.get('village') or address.get('municipality')
        return country, state, city
    except Exception:
        return None, None, None

# ---------------------------------------------------------------------------
# Main execution for /detect_location command
# ---------------------------------------------------------------------------
# Retrieve last saved location
lat = User.getData("user_latitude", user=u)
lon = User.getData("user_longitude", user=u)

if lat is None or lon is None:
    bot.sendMessage("No location found yet. Please send your location first.", chat_id=u)
else:
    country, state, city = reverse_geocode(lat, lon)
    
    if country:
        User.saveData("user_country", country, user=u)
    if state:
        User.saveData("user_state", state, user=u)
    if city:
        User.saveData("user_city", city, user=u)
    
    if country or state or city:
        loc_str = ", ".join([x for x in [country, state, city] if x])
        bot.sendMessage("Location detected:\n" + loc_str, chat_id=u)
    else:
        bot.sendMessage("Could not detect location automatically. Your coordinates are saved as: " + str(lat) + ", " + str(lon), chat_id=u)