from dash import Dash, html, dcc, callback, Output, Input
import plotly.express as px
import pandas as pd



# Загружаем данные (точно как в минимальном примере с dash.plotly.com)
df = pd.read_csv('https://raw.githubusercontent.com/plotly/datasets/master/gapminder_unfiltered.csv')

# Подготовка списков для элементов управления
years = sorted(df['year'].unique())
countries_list = sorted(df['country'].unique())
measures = ['lifeExp', 'pop', 'gdpPercap']  # числовые меры для осей и радиуса

app = Dash(__name__)

app.layout = html.Div([
    html.H1('Dashboard', style={'textAlign': 'center'}),
    html.Hr(),
    
    # === 1. Линейный график (сравнение нескольких стран) + 2 элемента управления ===
    html.Div([
        html.H3('1. Линейный график: сравнение стран'),
        html.Div([
            html.Label('Выберите страны (можно несколько):'),
            dcc.Dropdown(
                id='countries-dropdown',
                options=[{'label': country, 'value': country} for country in countries_list],
                value=['Canada', 'United States', 'China'],
                multi=True,
                style={'width': '60%'}
            ),
        ], style={'marginBottom': '10px'}),
        
        html.Div([
            html.Label('Выберите меру для оси Y:'),
            dcc.Dropdown(
                id='y-line-dropdown',
                options=[{'label': m, 'value': m} for m in measures],
                value='pop',
                style={'width': '40%'}
            ),
        ]),
        
        dcc.Graph(id='line-chart')
    ], style={'marginBottom': '40px'}),
    
    html.Hr(),
    
    # === Глобальный выбор года (для пузырьковой, топ-15 и круговой) ===
    html.Div([
        html.Label('Выберите год (кросс-фильтр для графиков 3, 4 и 5):'),
        dcc.Dropdown(
            id='year-dropdown',
            options=[{'label': str(y), 'value': y} for y in years],
            value=2007,
            style={'width': '30%'}
        ),
    ], style={'marginBottom': '25px'}),
    
    # === 3. Пузырьковая диаграмма + 3 элемента управления ===
    html.Div([
        html.H3('2. Пузырьковая диаграмма (выбор осей и радиуса)'),
        html.Div([
            html.Div([
                html.Label('Ось X:'),
                dcc.Dropdown(
                    id='x-bubble-dropdown',
                    options=[{'label': m, 'value': m} for m in measures],
                    value='gdpPercap',
                    style={'width': '90%'}
                ),
            ], style={'display': 'inline-block', 'width': '30%', 'marginRight': '10px'}),
            
            html.Div([
                html.Label('Ось Y:'),
                dcc.Dropdown(
                    id='y-bubble-dropdown',
                    options=[{'label': m, 'value': m} for m in measures],
                    value='lifeExp',
                    style={'width': '90%'}
                ),
            ], style={'display': 'inline-block', 'width': '30%', 'marginRight': '10px'}),
            
            html.Div([
                html.Label('Размер пузырька (радиус):'),
                dcc.Dropdown(
                    id='size-bubble-dropdown',
                    options=[{'label': m, 'value': m} for m in measures],
                    value='pop',
                    style={'width': '90%'}
                ),
            ], style={'display': 'inline-block', 'width': '30%'}),
        ]),
        dcc.Graph(id='bubble-chart')
    ], style={'marginBottom': '30px'}),
    
    # === 4. Топ-15 стран по населению ===
    html.Div([
        html.H3('3. Топ-15 стран по населению'),
        dcc.Graph(id='top15-chart')
    ], style={'marginBottom': '30px'}),
    
    # === 5. Круговая диаграмма по континентам ===
    html.Div([
        html.H3('4. Распределение населения по континентам'),
        dcc.Graph(id='pie-chart')
    ]),
    
    html.Hr()
],
    style={
        'fontFamily': 'Cascadia Code',   # ← ТВОЙ ЕДИНЫЙ ШРИФТ
        'fontSize': '16px',
        'lineHeight': '1.6',
        'color': '#82797A',
        'background':'#F5E9D4',

    }
)

# Callback для линейного графика (1 график)
@callback(
    Output('line-chart', 'figure'),
    Input('countries-dropdown', 'value'),
    Input('y-line-dropdown', 'value')
)
def update_line_chart(selected_countries, y_measure):
    if not selected_countries:
        return px.line(title="Выберите хотя бы одну страну")
    
    dff = df[df['country'].isin(selected_countries)]
    fig = px.line(
        dff, 
        x='year', 
        y=y_measure, 
        color='country',
        title=f'Динамика {y_measure} по странам',
        markers=True
    )
    fig.update_layout(height=500)
    return fig

# Callback для пузырьковой диаграммы
@callback(
    Output('bubble-chart', 'figure'),
    Input('x-bubble-dropdown', 'value'),
    Input('y-bubble-dropdown', 'value'),
    Input('size-bubble-dropdown', 'value'),
    Input('year-dropdown', 'value')
)
def update_bubble_chart(x_measure, y_measure, size_measure, selected_year):
    dff = df[df['year'] == selected_year]
    fig = px.scatter(
        dff,
        x=x_measure,
        y=y_measure,
        size=size_measure,
        color='continent',
        hover_name='country',
        title=f'Пузырьковая диаграмма за {selected_year} год',
        size_max=60,
        log_x=True if x_measure in ['pop', 'gdpPercap'] else False,
        log_y=True if y_measure in ['pop', 'gdpPercap'] else False
    )
    fig.update_layout(height=500)
    return fig

# Callback для топ-15 по населению
@callback(
    Output('top15-chart', 'figure'),
    Input('year-dropdown', 'value')
)
def update_top15_chart(selected_year):
    dff = df[df['year'] == selected_year].nlargest(15, 'pop')
    fig = px.bar(
        dff,
        x='country',
        y='pop',
        title=f'Топ-15 стран по населению в {selected_year} году',
        text='pop'
    )
    fig.update_layout(height=500, xaxis_tickangle=-45)
    return fig

# Callback для круговой диаграммы по континентам
@callback(
    Output('pie-chart', 'figure'),
    Input('year-dropdown', 'value')
)
def update_pie_chart(selected_year):
    dff = df[df['year'] == selected_year].groupby('continent', as_index=False)['pop'].sum()
    fig = px.pie(
        dff,
        names='continent',
        values='pop',
        title=f'Население по континентам в {selected_year} году'
    )
    fig.update_layout(height=500)
    return fig

if __name__ == '__main__':
    app.run(debug=True)