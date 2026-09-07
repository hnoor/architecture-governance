workspace "ARCH-008 violation" "Architecture scenario exceeding maximum dependency depth" {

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

      processing_service = container "Processing Service" {
        tags "application" "service layer"
      }

      storage_service = container "Storage Service" {
        tags "application" "service layer"
      }

      database = container "Database" {
        tags "database" "persistence layer"
      }

      # Intentional ARCH-008 violation:
      # Dependency depth is five.
      frontend -> api "Calls" "HTTPS"
      api -> backend "Uses"
      backend -> processing_service "Uses"
      processing_service -> storage_service "Uses"
      storage_service -> database "Uses"
    }

    Software_Developer -> softwaresystem__1 "Uses"
  }

  views {

    systemLandscape "system-landscape-arch-008" {
      include *
      autoLayout tb
      title "System Landscape"
    }

    container softwaresystem__1 "container-arch-008" {
      include *
      autoLayout tb
      title "Container View: ARCH-008 Violation"
    }
  }
}