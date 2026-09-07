workspace "ARCH-006 violation" "Architecture scenario containing an orphan component" {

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

      orphan_service = container "Unused Service" {
        tags "application" "service layer"
      }

      # Valid baseline dependencies
      frontend -> api "Calls" "HTTPS"
      api -> backend "Uses"
      backend -> database "Uses"

      # No relationships are defined for orphan_service.
      # This intentionally triggers ARCH-006.
    }

    Software_Developer -> softwaresystem__1 "Uses"
  }

  views {

    systemLandscape "system-landscape-arch-006" {
      include *
      autoLayout tb
      title "System Landscape"
    }

    container softwaresystem__1 "container-arch-006" {
      include *
      autoLayout tb
      title "Container View: ARCH-006 Violation"
    }
  }
}