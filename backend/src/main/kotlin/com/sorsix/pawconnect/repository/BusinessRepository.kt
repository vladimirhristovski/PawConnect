package com.sorsix.pawconnect.repository

import com.sorsix.pawconnect.common.BusinessStatusCodes
import com.sorsix.pawconnect.domain.Business
import org.springframework.data.domain.Page
import org.springframework.data.domain.Pageable
import org.springframework.data.jpa.repository.JpaRepository
import org.springframework.data.jpa.repository.JpaSpecificationExecutor
import org.springframework.data.jpa.repository.Query
import org.springframework.data.repository.query.Param

interface BusinessRepository :
    JpaRepository<Business, Long>,
    JpaSpecificationExecutor<Business> {
    @Query(
        "SELECT b FROM Business b JOIN FETCH b.type JOIN FETCH b.municipality JOIN FETCH b.status LEFT JOIN FETCH b.owner LEFT JOIN FETCH b.photos WHERE b.id = :id",
    )
    fun findByIdWithAssociations(
        @Param("id") id: Long,
    ): Business?

    @Query(
        """
        SELECT DISTINCT b FROM Business b
        JOIN FETCH b.type JOIN FETCH b.municipality JOIN FETCH b.status LEFT JOIN FETCH b.owner LEFT JOIN FETCH b.photos
        WHERE (:statusCode IS NULL OR b.status.code = :statusCode)
        AND b.deletedAt IS NULL
        """,
    )
    fun findAllWithAssociations(
        @Param("statusCode") statusCode: String?,
        pageable: Pageable,
    ): Page<Business>

    @Query(
        """
        SELECT DISTINCT b FROM Business b
        JOIN FETCH b.type JOIN FETCH b.municipality JOIN FETCH b.status LEFT JOIN FETCH b.owner LEFT JOIN FETCH b.photos
        WHERE b.owner.id = :ownerId
        AND b.deletedAt IS NULL
        """,
    )
    fun findByOwnerWithAssociations(
        @Param("ownerId") ownerId: Long,
        pageable: Pageable,
    ): Page<Business>

    @Query(
        """
        SELECT b FROM Business b JOIN FETCH b.municipality
        WHERE b.addressGeocoded = false
        AND b.status.code = '${BusinessStatusCodes.APPROVED}'
        AND b.deletedAt IS NULL
        """,
    )
    fun findByAddressGeocodedFalseAndDeletedAtIsNull(): List<Business>

    @Query(
        value = """
            SELECT b.*
            FROM businesses b
            JOIN business_types bt ON bt.id = b.type_id
            JOIN municipalities m ON m.id = b.municipality_id
            JOIN business_statuses bs ON bs.id = b.status_id
            WHERE b.deleted_at IS NULL
              AND bs.code = '${BusinessStatusCodes.APPROVED}'
              AND b.latitude IS NOT NULL
              AND b.longitude IS NOT NULL
              AND (:typeCode IS NULL OR bt.code = :typeCode)
              AND (:municipalityCode IS NULL OR m.code = :municipalityCode)
              AND (:namePattern IS NULL OR b.name ILIKE :namePattern)
              AND 6371 * acos(
                    LEAST(1.0, GREATEST(-1.0,
                      cos(radians(CAST(:lat AS double precision))) * cos(radians(CAST(b.latitude AS double precision))) *
                      cos(radians(CAST(b.longitude AS double precision)) - radians(CAST(:lng AS double precision)))
                      + sin(radians(CAST(:lat AS double precision))) * sin(radians(CAST(b.latitude AS double precision)))
                    ))
                  ) <= :radiusKm
            ORDER BY 6371 * acos(
                    LEAST(1.0, GREATEST(-1.0,
                      cos(radians(CAST(:lat AS double precision))) * cos(radians(CAST(b.latitude AS double precision))) *
                      cos(radians(CAST(b.longitude AS double precision)) - radians(CAST(:lng AS double precision)))
                      + sin(radians(CAST(:lat AS double precision))) * sin(radians(CAST(b.latitude AS double precision)))
                    ))
                  ) ASC
        """,
        countQuery = """
            SELECT count(*)
            FROM businesses b
            JOIN business_types bt ON bt.id = b.type_id
            JOIN municipalities m ON m.id = b.municipality_id
            JOIN business_statuses bs ON bs.id = b.status_id
            WHERE b.deleted_at IS NULL
              AND bs.code = '${BusinessStatusCodes.APPROVED}'
              AND b.latitude IS NOT NULL
              AND b.longitude IS NOT NULL
              AND (:typeCode IS NULL OR bt.code = :typeCode)
              AND (:municipalityCode IS NULL OR m.code = :municipalityCode)
              AND (:namePattern IS NULL OR b.name ILIKE :namePattern)
              AND 6371 * acos(
                    LEAST(1.0, GREATEST(-1.0,
                      cos(radians(CAST(:lat AS double precision))) * cos(radians(CAST(b.latitude AS double precision))) *
                      cos(radians(CAST(b.longitude AS double precision)) - radians(CAST(:lng AS double precision)))
                      + sin(radians(CAST(:lat AS double precision))) * sin(radians(CAST(b.latitude AS double precision)))
                    ))
                  ) <= :radiusKm
        """,
        nativeQuery = true,
    )
    fun findNearby(
        @Param("lat") lat: Double,
        @Param("lng") lng: Double,
        @Param("radiusKm") radiusKm: Double,
        @Param("typeCode") typeCode: String?,
        @Param("municipalityCode") municipalityCode: String?,
        @Param("namePattern") namePattern: String?,
        pageable: Pageable,
    ): Page<Business>
}
