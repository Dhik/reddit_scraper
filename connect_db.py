'''
This is a function with utilies to interact with the database.
'''

import psycopg2
#  from dotenv import load_dotenv
from sys import platform
import os
import json
import time
# import envkey

class Database:

    def __init__(self):
        pass

    def is_dev_mode(self):
        """
        Our aws production machines are always linux. We assume that if the
        underlying platform is linux, this script is run in production mode
        and the database connection can be done without a tunnel. Developers
        use a MacBook and hence the platform is not detected linux. In turn,
        we database connection will be performed through a local tunnel.
        """
        if platform == "linux" or platform == "linux2":
            return False

        return True

    def connect_to_db(self, encoding="utf8mb4", database=None):
        """
        We connect to the database.
        """

        #load_dotenv('.env')
        # import envkey

        __HOST__ = self.host
        __USER__ = self.user
        __PASSWORD__ = self.password
        __DB__ = self.database

        DEV_MODE = self.is_dev_mode()

        # We use localhost port forwarding when running locally 127.0.0.1:3306
        # if DEV_MODE:
        #     __HOST__ = "127.0.0.1"

        for current_attempt in range(0, 20):
            try:
                self.connection = psycopg2.connect(host=__HOST__, user=__USER__, password=__PASSWORD__,
                                                     database=__DB__)
                self.cursor = self.connection.cursor()

                #  We break out of attempting to connect if we succeed to connect.
                break
            except Exception as e:
                print('Connecting to db failed.')
                print(e)
                print('Sleeping for 10 seconds.')
                time.sleep(30)

                #  We try again to connect.
                continue


    def connect_to_db_read_only(self, encoding="utf8mb4"):
        """
        We connect to the database.
        """

        __HOST__ = self.host
        __USER__ = self.user
        __PASSWORD__ = self.password
        __DB__ = self.database

        DEV_MODE = self.is_dev_mode()

        # We use localhost port fowarding when running locally 127.0.0.1:3306
        # if DEV_MODE:
        #     __HOST__ = "127.0.0.1"

        for current_attempt in range(0, 5):
            try:
                connection = psycopg2.connect(host=__HOST__, user=__USER__, password=__PASSWORD__,
                                                     database=__DB__, use_unicode=True, charset=encoding)
                cursor = connection.cursor()

                #  We break out of attempting to connect if we succeed to connect.
                break
            except Exception as e:
                print('Connecting to db failed.')
                print(e)
                print('Sleeping for 5 seconds.')
                time.sleep(5)

                #  We try again to connect.
                continue

        self.connection = connection
        self.cursor = cursor



    def execute_query_multiple_values(self, query, values):
        """
        We are executing a database query.
        """

        try:
            self.cursor.execute(query, values)
            print('Successfully queried DB.')
        except Exception as e:
            print('Query failed')
            print(e)

    def execute_query_multipe_values_from_dict(self, table_name, columns, values):
        # Build the SQL statement to insert the input data into the table
        insert_sql = f"""
                        INSERT INTO {table_name} ({','.join(element for element in columns)}) VALUES ({','.join(['%s' for _ in columns])})
                        """

        # Execute the SQL statement to insert the input data into the table
        self.cursor.execute(insert_sql, tuple(values))
        # Close the database connection and cursor
        self.connection.commit()
        # self.cursor.close()
        # self.connection.close()

    def execute_query_no_values(self, query):
        """
        We are executing a database query.
        """

        try:
            self.cursor.execute(query)
        except Exception as e:
            print('Query failed')
            print(e)

    def check_if_entry_exits(self, table, column, value):

        query = f"""
        SELECT COUNT(*) > 0
        FROM {table}
        WHERE {column} = '{value}'
        """
        query = query.replace('\n', ' ').replace('\t', ' ')
        self.cursor.execute(query)
        result = self.fetch_results()
        result = result[0][0]

        return result


    def find_primary_key(self, table, column, value, primary_key):

        query = f"""
        SELECT {primary_key}
        FROM {table}
        WHERE {column} = '{value}'
        """
        query = query.replace('\n', ' ').replace('\t', ' ')
        self.cursor.execute(query)
        result = self.fetch_results()

        try:
            result = result[0][0]
        except:
            result = None

        return result

    def execute_query(self, query, values):
        """
        We are executing a database query.
        """

        try:
            self.cursor.execute(query, (values,))
        except Exception as e:
            print('Query failed')
            print(e)


    def fetch_results(self):
        """
        We are fetching the results from the past query.
        """
        results = self.cursor.fetchall()
        return results


    def db_disconnect(self):
        """
        We are disconnecting from the db.
        """
        self.connection.close()

        return ('CONNECTION-DISCONNECTED')


    def db_commit(self):
        """
        We are committing a change.
        """
        self.connection.commit()

        return ('CONNECTION-COMMITTED')


    def save_to_db_multiple_values(self, table_name, field_names, values):
        """
        Save a list of values to the database.
        """

        try:
            places_holders = ', '.join(["%s" for element in field_names])
            field_names = ', '.join(field_names)

            query = "INSERT INTO " + table_name + " (" + field_names + ") VALUES (" + places_holders + ")"

            self.cursor.execute(query, values)
            self.connection.commit()
            self.connection.close()
            print('Successfully saved to DB.')

        except Exception as e:
            print(e)

    def save_to_db_multiple_values_update_existing(self, table_name, field_names, row_identifier, row_identifier_value, values):
        """
        Save a list of values to the database.
        """

        try:
            field_names = '=%s, '.join([element for element in field_names])
            field_names = field_names + '=%s'

            query = f"""
                        UPDATE {table_name} 
                        SET {field_names} 
                        WHERE {row_identifier} = {row_identifier_value}
                        """

            self.cursor.execute(query, values)
            self.connection.commit()
            self.connection.close()

        except Exception as e:
            print(e)

    def execute_query_return_result(self, sql_query):
        self.connect_to_db()
        self.cursor.execute(sql_query)
        result = self.fetch_results()
        self.db_disconnect()
        return result