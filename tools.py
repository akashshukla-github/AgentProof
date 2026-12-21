from database import get_connection


def cancel_order(customer_id, order_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""     
        UPDATE orders
        SET status = 'Cancelled'
        WHERE order_id = ?
        AND customer_id = ?
        AND status  = 'Active'
        """,(order_id,customer_id))

    conn.commit()
    rows_updated = cursor.rowcount
    conn.close()

    return rows_updated == 1


    # Save changes

    # Check how many rows were modified

    # Close connection

    # Return whether cancellation succeeded