workspace "ARCH-005 violation" "Architecture scenario containing a direct API to Database dependency" {

  model {

    Software_Developer = person "Person" "A person who uses the system" "Person"

    softwaresystem__1 = softwareSystem "Software System" {
      description "A software system"
      tags "Software System"

      frontend = container "Frontend" {
        tags "webapp" "ui layer" "web browser"
      }

      api = container "API" {
        tags "api" "api layer"
      }

      backend = container "Backend" {
        tags "application" "service layer"
      }

      database = container "Database" {
        tags "database" "persistence layer"
      }

      # Valid baseline dependencies
      frontend -> api "Calls" "HTTPS"
      api -> backend "Uses"
      backend -> database "Uses"

      # Intentional ARCH-005 violation:
      # API accesses the database directly.
      api -> database "Uses"
    }

    Software_Developer -> softwaresystem__1 "Uses"
  }

  views {

    systemLandscape "system-landscape-arch-005" {
      include *
      autoLayout tb
      title "System Landscape"
    }

    container softwaresystem__1 "container-arch-005" {
      include *
      autoLayout tb
      title "Container View: ARCH-005 Violation"
    }
  }
}