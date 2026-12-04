# Import python packages
import streamlit as st
# from snowflake.snowpark.context import get_active_session
from snowflake.snowpark.functions import col # To use a Snowpark column function named `col`, we need to import it into our app. We’ll place the import statement close to where we plan to use it. This makes it easier for beginners to understand why it was imported and how it is used. In a later lab, we’ll move it up with other import statements to demonstrate better code organization.
import requests  
import snowflake.snowpark._internal
import pandas as pd


# Write directly to the app
st.title(f":cup_with_straw: Customize Your Smoothie :cup_with_straw:")
st.write(
  """Choose the fruits you want in your custom Smoothie!
  """
)

name_on_order = st.text_input('Name on Smoothie:')
st.write('The name on your Smoothie will be:', name_on_order)

# option = st.selectbox(
#     "What is your favourite fruit?",
#     ("Banana", "Strawberries", "Peaches"))

# st.write("Your favourite fruit is:", option)

cnx = st.connection("snowflake") #adding it inorder to work in Snis
session = cnx.session()
# session = get_active_session()
# my_dataframe = session.table("smoothies.public.fruit_options").select(col('FRUIT_NAME'))
my_dataframe = session.sql("SELECT FRUIT_NAME,SEARCH_ON FROM smoothies.public.fruit_options")
# st.dataframe(data = my_dataframe, use_container_width=True)
# st.stop()

#Convert the snowpark Dataframe to PAndas Dataframe so we can use the LOC function
pd_df= my_dataframe.to_pandas()
# st.dataframe(pd_df)
# st.stop()

# The Streamlit Multi-select Widget
# Add a Multiselect
# If you’d like to copy/paste the code from Streamlit, go to their website, search for multiselect, and grab a sample snippet. 
#     Otherwise, you can simply type the code shown in the example.

# Also, comment out the line that shows the dataframe on the page. 
#     This keeps the app tidy, and you can always uncomment it later if you need to inspect the dataframe.

ingredients_list = st.multiselect(
    'Choose up to 5 ingredients:', 
    my_dataframe,
    max_selections=5
) #We tell users to choose up to 5 ingredients, but note that we are not enforcing that limit in code. Hence more than 5 is possible

# We store the multiselect selections in a variable called `ingredients`. We can then write `ingredients` back out to the screen.
# The ingredients variable is an object (data type) called a LIST.
# A LIST is different from a DATAFRAME, which is also different from a STRING.

if ingredients_list:
    # st.write(ingredients_list) # Output as a list with array format[0: "Apples",1: "Cantaloupe"...]
    # st.text(ingredients_list) #Output as an array without position ['Apples','Cantaloupe'...]
  
#change list to String
    ingredients_string = ''
    for fruit_chosen in ingredients_list:
        ingredients_string += fruit_chosen + ' '
        
        search_on=pd_df.loc[pd_df['FRUIT_NAME'] == fruit_chosen, 'SEARCH_ON'].iloc[0]
        st.write('The search value for ', fruit_chosen,' is ', search_on, '.')
        
        st.subheader(fruit_chosen + 'Nutrition Information')
        url = f"https://my.smoothiefroot.com/api/fruit/{fruit_chosen.strip()}"
        smoothiefroot_response = requests.get(url)
        # st.text(smoothiefroot_response.json())
        sf_df = st.dataframe(data=smoothiefroot_response.json(), use_container_width = True)

    # st.write(ingredients_string)
    my_insert_stmt = """ insert into smoothies.public.orders(ingredients,name_on_order) 
        values('"""+ ingredients_string+ """','"""+ name_on_order+ """')"""
    # st.write(my_insert_stmt)
    # st.stop()

    time_to_insert = st.button('Submit Order')
    
    if time_to_insert:
        session.sql(my_insert_stmt).collect()
        st.success('Your Smoothie is ordered, '+ name_on_order+ '!', icon="✅")


      
