import pandas as pd
import re

def preprocess(data):

    pattern = r'\[?\d{1,2}[/-]\d{1,2}[/-]\d{2,4}[,\]]\s\d{1,2}:\d{2}(?::\d{2})?\s?(?:[aApP]\.?[mM]\.?)?\s?[-~]?\s?'

    dates = re.findall(pattern, data)

    messages = re.split(pattern, data)[1:]

    # 2. Build the DataFrame
    df = pd.DataFrame({'user_message': messages, 'message_date': dates})

    # 3. Clean up the messages (removing the leading '] ' and trailing newline)
    df['user_message'] = df['user_message'].str.lstrip('] ').str.strip()

    # 4. Format the date column
    # Changed %d/%m/%y to %m/%d/%y because '6/13/26' indicates Month/Day/Year format
    df['message_date'] = pd.to_datetime(df['message_date'].str.strip(), format='[%m/%d/%y, %I:%M:%S %p')
    df.rename(columns={'message_date': 'date'}, inplace=True)
    
    users=[]
    messages=[]
    for message in df['user_message']:
        entry=re.split(r'([\w\W]+?):\s',message)
        if entry[1:]:
            users.append(entry[1])
            messages.append(entry[2])
        else:
            users.append('group_notification')
            messages.append(entry[0])

    df['user']=users
    df['message']=messages
    df.drop(columns=['user_message'],inplace=True)

    df['year']=df['date'].dt.year

    df['month']=df['date'].dt.month_name()

    df['day']=df['date'].dt.day

    df['hour']=df['date'].dt.hour

    df['minute']=df['date'].dt.minute

    return df
