"""Interactive sensitivity analysis. No network request or unpickling on startup."""
from pathlib import Path
import json
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from scenarios import project

st.set_page_config(page_title='Rice insurance | Enrollment planner',layout='wide')
r=json.loads(Path(__file__).with_name('results.json').read_text())
keys={'All households':'pooled','Local area fixed effects':'admin_fe',
      'Published specification':'paper','Wider geographic clusters':'broad_cluster'}
ink,green,warm='#173744','#007768','#ac5019'
st.markdown("""<style>
.block-container{max-width:1160px;padding-top:2.8rem;padding-bottom:2rem}
[data-testid="stMetricValue"]{font-size:2rem}
[data-testid="stSidebar"]{min-width:295px}
</style>""",unsafe_allow_html=True)
with st.sidebar:
    st.header('Set the scenario')
    n=st.slider('Later participants',100,10000,1000,100,
                help='Participants in villages whose round-one default would change.')
    keep=st.slider('Effect retained (%)',0,100,100,5,
                   help='A fixed transfer assumption. Use 50% to halve the historical effect and both limits.')
    hurdle=st.slider('Target per 1,000',0,200,50,5,
                     help='Minimum additional purchases needed for expansion. The starting value is illustrative.')
    name=st.selectbox('Evidence',list(keys))
    st.caption('Compare villages that use a buy default in round one with villages that require signing up. Both share prior decisions in round two.')
    st.caption('The sample is historical. Changes in disclosure, prices or consent require a local test.')
m=r['estimates'][keys[name]]
s=project(m,n,keep/100,hurdle)
st.markdown('**JIANGXI &nbsp; / &nbsp; RICE INSURANCE**')
st.title('Will the first meeting change the second?')
st.write('Expected extra purchases in the second round if the first round switches from opt-in to opt-out.')
a,b,c=st.columns([1.1,1.25,1.1])
a.metric('Extra buyers', f"{s['estimate']:,.1f}")
b.metric('95% interval',f"{s['lower']:,.1f} – {s['upper']:,.1f}")
c.metric('Expansion target',f"{s['target']:,.1f}")
explain={'Pilot only':'The estimate clears the target, but the lower confidence limit does not.',
         'Hold expansion':'The point estimate does not exceed the target.',
         'Clears the target':'The lower limit exceeds the target. Require local confirmation and consent checks before expansion.'}
st.info(f"**{s['decision']}**  ·  {explain[s['decision']]}")
top=max(s['upper'],s['target'],n*.07)*1.14
fig=go.Figure()
fig.add_trace(go.Scatter(x=[s['lower'],s['upper']],y=[0,0],mode='lines+markers',
    line=dict(color=green,width=6),marker=dict(symbol='line-ns',size=21,line=dict(width=2,color=green)),
    name='95% interval',hovertemplate='%{x:.1f} additional buyers<extra></extra>'))
fig.add_trace(go.Scatter(x=[s['estimate']],y=[0],mode='markers',marker=dict(size=20,color=green,
    line=dict(width=3,color='white')),name='Estimate',hovertemplate='%{x:.1f} extra buyers<extra></extra>'))
fig.add_vline(x=s['target'],line_dash='dash',line_color=warm,line_width=2)
fig.add_annotation(x=s['target'],y=.62,text=f"Target {s['target']:,.1f}",showarrow=False,
                   xanchor='left' if s['target']<top*.22 else 'center',font=dict(size=14,color=warm))
fig.add_annotation(x=s['estimate'],y=-.48,text=f"Estimate {s['estimate']:,.1f}",showarrow=False,
                   xanchor='left' if s['estimate']<top*.22 else 'center',font=dict(size=14,color=green))
fig.update_layout(height=215,showlegend=False,margin=dict(l=12,t=10,b=38,r=14),
    plot_bgcolor='#f4f8f7',paper_bgcolor='#f4f8f7',font_color=ink,
    xaxis=dict(range=[-top*.03,top],gridcolor='#dfe8e5',zerolinecolor='#adbeb9',title='Extra buyers versus first-round opt-in',fixedrange=True),
    yaxis=dict(visible=False,range=[-.8,.95],fixedrange=True))
st.plotly_chart(fig,width='stretch',config={'displayModeBar':False},theme=None)
st.caption(f"{m['n']:,} households · {m['g']} clusters · Historical effect {100*m['estimate']:.2f} percentage points. "
           f"Both limits scale with {n:,} participants and {keep}% retention. This interval covers estimation uncertainty conditional on those inputs, not future outcome variation.")
st.subheader('What if less of the effect carries over?')
comparison=[]
for pct in sorted({25,50,75,100,keep},reverse=True):
    a=project(m,n,pct/100,hurdle)
    comparison.append({'Effect retained':f'{pct}%','Extra buyers':f"{a['estimate']:,.1f}",
        '95% interval':f"{a['lower']:,.1f} – {a['upper']:,.1f}",'Decision':a['decision']})
st.dataframe(pd.DataFrame(comparison),hide_index=True,width='stretch')
st.download_button('Download this scenario',pd.DataFrame([{'model':name,**s}]).to_csv(index=False),
                   'rice_scenario.csv',mime='text/csv')
with st.expander('How to interpret the comparison'):
    st.write('The first meeting required a signature either to buy or to decline. The later group received information on early purchases. The outcome is that later group’s own decision. The experiment did not randomize disclosure versus silence in this extract.')
    st.write('The historical comparison assumes village randomization held, participation did not select different buyers, and spillovers across villages were limited. A 10% missing share in each arm with opposite extreme outcomes could reverse the result.')
    st.write('The default analysis uses sample shares, with uncertainty clustered at the natural village. The published specification uses controls and administrative village effects on 1,378 complete rows. The wider-cluster check groups by 44 administrative villages.')
    st.write('Extra buyers = participants × retention × estimated rate difference. The target affects the decision only. At zero retention the projected effect is zero by assumption. The tool does not estimate profits, welfare or the probability of hitting the target.')
    st.markdown('[Cai, de Janvry & Sadoulet (2015), Table 6](https://doi.org/10.1257/app.20130442) · [Public data](https://vincentarelbundock.github.io/Rdatasets/doc/causaldata/social_insure.html)')
