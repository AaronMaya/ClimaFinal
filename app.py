import os
from flask import Flask, render_template, request
import requests
from wand.image import Image
from wand.drawing import Drawing
from wand.color import Color

app = Flask(__name__)

API_KEY = os.getenv('OPENWEATHER_API_KEY', '297f5c0ef9cd1057dc7dd3c7199ebb3f')

def generar_imagen_clima(data):
    # Limpiamos el nombre de la ciudad para el archivo
    nombre_limpio = data['ciudad'].replace(" ", "_")
    path_imagen = f"static/clima_{nombre_limpio}.png"
    
    if not os.path.exists('static'):
        os.makedirs('static')

    # Mapa de colores de fondo según el clima
    color_map = {
        'Clear': '#4facfe',
        'Clouds': '#7f8c8d',
        'Rain': '#2c3e50',
        'Drizzle': '#34495e',
        'Thunderstorm': '#1a1a1a',
        'Snow': '#dcdde1'
    }
    bg_color = color_map.get(data['main_clima'], '#667eea')

    with Image(width=500, height=250, background=Color(bg_color)) as img:
        with Drawing() as draw:
            # Ruta de la fuente instalada en el contenedor
            draw.font = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
            
            # --- DIBUJO DEL ICONO GEOMÉTRICO ---
            draw.stroke_color = Color('white')
            draw.stroke_width = 1
            clima = data['main_clima']

            if clima == 'Clear':
                # Dibujamos un Sol
                draw.fill_color = Color('#f1c40f')
                draw.circle((400, 100), (400, 140)) # Centro (400,100), Radio 40
            
            elif clima == 'Clouds':
                # Dibujamos una Nube (unión de círculos)
                draw.fill_color = Color('#ffffff')
                draw.circle((380, 110), (380, 140))
                draw.circle((420, 110), (420, 140))
                draw.circle((400, 90), (400, 120))
            
            elif clima in ['Rain', 'Drizzle', 'Thunderstorm']:
                # Nube Gris + Gotas de lluvia
                draw.fill_color = Color('#bdc3c7')
                draw.circle((380, 100), (380, 130))
                draw.circle((420, 100), (420, 130))
                draw.circle((400, 80), (400, 110))
                # Dibujo de líneas de lluvia
                draw.stroke_color = Color('#3498db')
                draw.line((385, 130), (380, 150))
                draw.line((400, 130), (395, 150))
                draw.line((415, 130), (410, 150))

            # --- TEXTO DE LA TARJETA ---
            draw.fill_color = Color('white')
            draw.stroke_color = Color('transparent')
            
            draw.font_size = 40
            draw.text(30, 70, f"{data['ciudad']}, {data['pais']}")
            
            draw.font_size = 70
            draw.text(30, 160, f"{data['temperatura']}°C")
            
            draw.font_size = 22
            draw.text(30, 210, f"Estado: {data['descripcion']}")
            
            draw(img)
        img.save(filename=path_imagen)
    
    return path_imagen

def get_weather(city):
    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {'q': city, 'appid': API_KEY, 'units': 'metric', 'lang': 'es'}
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        if response.status_code == 200:
            clima_info = {
                'ciudad': data['name'],
                'pais': data['sys']['country'],
                'temperatura': round(data['main']['temp'], 1),
                'descripcion': data['weather'][0]['description'].capitalize(),
                'icono': data['weather'][0]['icon'],
                'humedad': data['main']['humidity'],  
                'viento': data['wind']['speed'],      
                'main_clima': data['weather'][0]['main'] 
            }
            # Generamos la imagen con el dibujo dinámico
            clima_info['ruta_imagen'] = generar_imagen_clima(clima_info)
            return clima_info
        else:
            return {'error': data.get('message', 'Ciudad no encontrada').capitalize()}
    except Exception as e:
        return {'error': f'Error de conexión: {str(e)}'}

@app.route('/', methods=['GET', 'POST'])
def index():
    weather = None
    error = ""
    if request.method == 'POST':
        city = request.form.get('city', '').strip()
        if city:
            result = get_weather(city)
            if 'error' in result:
                error = result['error']
            else:
                weather = result
    return render_template('index.html', weather=weather, error=error)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)