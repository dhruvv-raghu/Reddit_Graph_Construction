from neo4j import GraphDatabase
import json

class Neo4jConnection:
    def __init__(self, uri, user, password):
        """Initialize Neo4j connection and set up schema constraints"""
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self.clear_database()  # Clear database before setting up schema
        self.setup_schema()
    
    def clear_database(self):
        """Delete all nodes and relationships in the database"""
        query = """
        MATCH (n)
        DETACH DELETE n
        """
        with self.driver.session() as session:
            session.run(query)
            print("Database cleared successfully")

    def setup_schema(self):
        """Set up initial schema constraints and indexes"""
        constraints = [
            "CREATE CONSTRAINT comment_id IF NOT EXISTS FOR (c:Comment) REQUIRE c.id IS UNIQUE",
            "CREATE CONSTRAINT post_id IF NOT EXISTS FOR (p:Post) REQUIRE p.id IS UNIQUE"
        ]
        
        indexes = [
            "CREATE INDEX comment_author IF NOT EXISTS FOR (c:Comment) ON (c.author)",
            "CREATE INDEX comment_score IF NOT EXISTS FOR (c:Comment) ON (c.score)"
        ]
        
        with self.driver.session() as session:
            for constraint in constraints:
                try:
                    session.run(constraint)
                except Exception as e:
                    print(f"Warning: Constraint creation failed: {e}")
            
            for index in indexes:
                try:
                    session.run(index)
                except Exception as e:
                    print(f"Warning: Index creation failed: {e}")
    
    def close(self):
        """Close the driver connection"""
        self.driver.close()
    
    def run_query(self, query, parameters=None):
        """Execute a Cypher query"""
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return [record for record in result]

    def load_comments_from_json(self, json_file_path):
        """Load comments from a JSON file and create nodes"""
        try:
            with open(json_file_path, 'r') as file:
                comments = json.load(file)
                
            if isinstance(comments, dict):
                comments = [comments]  # Convert single object to list
                
            for comment in comments:
                self.create_comment(comment)
            print(f"Successfully loaded {len(comments)} comments from {json_file_path}")
        except Exception as e:
            print(f"Error loading comments from JSON: {e}")

    def create_comment(self, comment_data):
        """Create a new comment node with conditional relationships."""
        query = """
        MERGE (c:Comment {id: $id})
        SET c += $properties

        // Create or match the post from link_id
        WITH c
        MERGE (op:Post {id: substring($link_id, 3)})
        MERGE (c)-[:BELONGS_TO]->(op)

        // Handle parent relationships
        WITH c, substring($parent_id, 1, 2) AS parent_type, substring($parent_id, 3) AS parent_key
        OPTIONAL MATCH (parent:Post {id: parent_key})
          WHERE parent_type = 't3'
        OPTIONAL MATCH (parentComment:Comment {id: parent_key})
          WHERE parent_type = 't1'
        FOREACH (_ IN CASE WHEN parent IS NOT NULL THEN [1] ELSE [] END |
          MERGE (c)-[:REPLIES_TO_POST]->(parent)
        )
        FOREACH (_ IN CASE WHEN parentComment IS NOT NULL THEN [1] ELSE [] END |
          MERGE (c)-[:REPLIES_TO_COMMENT]->(parentComment)
        )
        """
        properties = {
            'author': comment_data['author'],
            'body': comment_data['body'],
            'score': comment_data['score'],
            'ups': comment_data['ups'],
            'parent_id': comment_data['parent_id']
        }
        parameters = {
            'id': comment_data['id'],
            'properties': properties,
            'parent_id': comment_data['parent_id'],
            'link_id': comment_data['link_id']
        }

        try:
            with self.driver.session() as session:
                session.run(query, parameters)
            return True
        except Exception as e:
            print(f"Error creating comment: {e}")
            return False

    def get_comment_thread(self, post_id):
        """Get all comments for a specific post with their replies"""
        query = """
        MATCH (p:Post {id: $post_id})<-[:BELONGS_TO]-(c:Comment)
        OPTIONAL MATCH reply_path=(c)<-[:REPLIES_TO_COMMENT*]-(replies:Comment)
        WITH c, collect({
            reply: replies,
            depth: length(reply_path)
        }) as replies
        RETURN c {
            .id,
            .author,
            .body,
            .score,
            replies: replies
        } as comment
        ORDER BY c.score DESC
        """
        return self.run_query(query, {'post_id': post_id})

    def get_user_comments(self, username, page=1, page_size=10):
        """Get comments by a specific user with pagination."""
        query = """
        MATCH (c:Comment {author: $username})
        RETURN c {
            .id,
            .body,
            .score,
            .parent_id
        } AS comment
        ORDER BY c.score DESC
        SKIP $skip
        LIMIT $limit
        """
        parameters = {
            'username': username,
            'skip': (page - 1) * page_size,
            'limit': page_size
        }
        return self.run_query(query, parameters)

    def get_top_posts(self, limit=10):
        """Get top posts ranked by total comment scores."""
        query = """
        MATCH (p:Post)<-[:BELONGS_TO]-(c:Comment)
        WITH p, count(c) as comment_count, sum(c.score) as total_score
        RETURN {
            post_id: p.id,
            comment_count: comment_count,
            total_score: total_score,
            average_score: toFloat(total_score) / comment_count
        } as post_stats
        ORDER BY total_score DESC
        LIMIT $limit
        """
        return self.run_query(query, {'limit': limit})

    def delete_comment(self, comment_id):
        """Delete a comment and its relationships."""
        query = """
        MATCH (c:Comment {id: $comment_id})
        OPTIONAL MATCH (c)-[r]-()
        DELETE r, c
        """
        try:
            self.run_query(query, {'comment_id': comment_id})
            return True
        except Exception as e:
            print(f"Error deleting comment: {e}")
            return False

    def get_most_active_users(self, limit=10):
        """Get the most active users by comment count and total score."""
        query = """
        MATCH (c:Comment)
        WITH c.author as username, count(c) as comment_count, sum(c.score) as total_score
        RETURN {
            username: username,
            comment_count: comment_count,
            total_score: total_score,
            average_score: toFloat(total_score) / comment_count
        } as user_stats
        ORDER BY comment_count DESC
        LIMIT $limit
        """
        return self.run_query(query, {'limit': limit})


# Example usage:
if __name__ == "__main__":
    try:
        # Initialize connection
        db = Neo4jConnection(
            uri="bolt://localhost:7687",
            user="neo4j",
            password="SCProject"  # Replace with your actual password
        )
        
        # Load comments from JSON file
        db.load_comments_from_json('comment_jsons/split_1.json')
        
        # Example: Get top posts
        print("\nTop Posts:")
        top_posts = db.get_top_posts(limit=5)
        for post in top_posts:
            print(json.dumps(post, indent=2))

        # Example: Get comment hierarchy for a specific post
        print("\nComment Hierarchy:")
        hierarchy = db.get_comment_thread('example_post_id')
        print(json.dumps(hierarchy, indent=2))

        # Example: Get user's comments
        print("\nUser Comments:")
        user_comments = db.get_user_comments('example_username')
        for comment in user_comments:
            print(json.dumps(comment, indent=2))

        # Example: Get most active users
        print("\nMost Active Users:")
        active_users = db.get_most_active_users(limit=5)
        for user in active_users:
            print(json.dumps(user, indent=2))
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Always close the connection
        db.close()
