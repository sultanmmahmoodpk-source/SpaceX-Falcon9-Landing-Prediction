import pandas as pd
from dash import Dash, html, dcc, Input, Output
import plotly.express as px

url = "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/spacex_launch_dash.csv"
spacex_df = pd.read_csv(url)
max_payload = spacex_df['Payload Mass (kg)'].max()
min_payload = spacex_df['Payload Mass (kg)'].min()

app = Dash(__name__)

site_options = [{'label': 'All Sites', 'value': 'ALL'}] + \
               [{'label': s, 'value': s} for s in sorted(spacex_df['Launch Site'].unique())]

app.layout = html.Div([
    html.H1('SpaceX Launch Records Dashboard',
            style={'textAlign': 'center', 'color': '#503D36', 'fontSize': 36}),

    # Task 1: launch site dropdown
    dcc.Dropdown(id='site-dropdown', options=site_options, value='ALL',
                 placeholder='Select a Launch Site here', searchable=True),
    html.Br(),

    # Task 2: pie chart
    dcc.Graph(id='success-pie-chart'),
    html.Br(),

    # Task 3: payload slider
    html.P("Payload range (Kg):"),
    dcc.RangeSlider(id='payload-slider', min=0, max=10000, step=1000,
                    marks={i: str(i) for i in range(0, 10001, 2500)},
                    value=[min_payload, max_payload]),

    # Task 4: scatter chart
    dcc.Graph(id='success-payload-scatter-chart'),
])

@app.callback(Output('success-pie-chart', 'figure'),
              Input('site-dropdown', 'value'))
def update_pie(site):
    if site == 'ALL':
        data = spacex_df[spacex_df['class'] == 1].groupby('Launch Site').size().reset_index(name='count')
        fig = px.pie(data, values='count', names='Launch Site',
                     title='Total Successful Launches by Site')
    else:
        d = spacex_df[spacex_df['Launch Site'] == site]['class'].value_counts().reset_index()
        d.columns = ['class', 'count']
        d['class'] = d['class'].map({1: 'Success', 0: 'Failed'})
        fig = px.pie(d, values='count', names='class',
                     title=f'Success vs Failed Launches for {site}')
    return fig

@app.callback(Output('success-payload-scatter-chart', 'figure'),
              [Input('site-dropdown', 'value'), Input('payload-slider', 'value')])
def update_scatter(site, payload_range):
    low, high = payload_range
    df = spacex_df[(spacex_df['Payload Mass (kg)'] >= low) &
                   (spacex_df['Payload Mass (kg)'] <= high)]
    if site == 'ALL':
        title = 'Payload vs Outcome for All Sites'
    else:
        df = df[df['Launch Site'] == site]
        title = f'Payload vs Outcome for {site}'
    fig = px.scatter(df, x='Payload Mass (kg)', y='class',
                     color='Booster Version Category', title=title)
    return fig

if __name__ == '__main__':
    app.run()
