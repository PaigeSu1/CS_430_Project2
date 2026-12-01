
from import_bodex import (
    DATA,
    read_allocation,
    get_source_path,
    create_ingest_run,
    register_asset,
    register_object,
    register_split
)

from db_connection import connect_to_database


def main():

    # Select the first assigned source file.
    row = read_allocation()[0]

    source_path = get_source_path(row)

    # Locate the original object mesh.
    mesh_reference = row["mesh_reference"]

    mesh_relative = mesh_reference.split(
        "::", 1
    )[-1]

    mesh_path = DATA / mesh_relative

    if not mesh_path.is_file():

        raise FileNotFoundError(
            f"Missing mesh: {mesh_path}"
        )

    connection = connect_to_database()

    cursor = connection.cursor()

    try:

        # Create an import operation.
        run_id = create_ingest_run(cursor)

        print("Ingest run created:", run_id)

        # Register the original grasp file.
        source_asset_id = register_asset(
            cursor,
            row["source_file"],
            source_path,
            "npy",
            run_id
        )

        print(
            "Source asset registered:",
            source_asset_id
        )

        # Register the original object mesh.
        mesh_asset_id = register_asset(
            cursor,
            mesh_reference,
            mesh_path,
            "mesh",
            run_id
        )

        print(
            "Mesh asset registered:",
            mesh_asset_id
        )

        # Register the research object.
        object_id = register_object(
            cursor,
            row,
            mesh_asset_id,
            run_id
        )

        print("Object registered:", object_id)

        # Register both split assignments.
        register_split(
            cursor,
            object_id,
            row,
            run_id
        )

        print("Split assignment registered.")

        # Verify the object and its split.
        cursor.execute("""
            SELECT
                o.source_object_id,
                o.category,
                s.split,
                s.source_official_split
            FROM objects o
            JOIN split_assignments s
                ON o.object_id = s.object_id
            WHERE o.object_id = %s
        """, (object_id,))

        print("\nDATABASE TEST RESULT:")

        for result in cursor.fetchall():
            print(result)

        print("\nDatabase insertion test: PASS")

    except Exception as error:

        print("\nDatabase insertion test: FAIL")
        print(error)

        raise

    finally:

        # Undo the test inserts.
        # The database remains unchanged.
        connection.rollback()

        print("\nTest transaction rolled back.")

        cursor.close()
        connection.close()


if __name__ == "__main__":

    main()